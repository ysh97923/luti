import assert from "node:assert/strict";
import { execFile } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdtemp, readdir, rm, stat, utimes, writeFile } from "node:fs/promises";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import path from "node:path";
import test from "node:test";
import { promisify } from "node:util";

const execute = promisify(execFile);

test("formula SVG cache, request budgets and rapid question switching", async (t) => {
  const directory = await mkdtemp(path.join(tmpdir(), "formula-svg-test-"));
  process.env.NODE_ENV = "test";
  process.env.REQUIRE_API_AUTH = "false";
  process.env.TRUST_PROXY = "true";
  process.env.FORMULA_CACHE_DIR = path.join(directory, "http");
  // Exercise the shipped defaults even when the caller has deployment overrides.
  for (const key of ["RATE_LIMIT_WINDOW_MS", "FORMULA_RATE_LIMIT_MAX_REQUESTS",
    "FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS", "FORMULA_MAX_PENDING_RENDERS"]) delete process.env[key];

  const { default: config } = await import("../dist/config/base-config.js");
  const { FormulaSvgCache } = await import("../dist/services/formulaSvgCache.js");
  const { FormulaToSvgService } = await import("../dist/services/formulaToSvgService.js");
  const { createApp } = await import("../dist/app.js");
  const server = createServer(createApp().callback());
  t.mock.method(console, "log", () => {});
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const baseUrl = `http://127.0.0.1:${server.address().port}`;

  async function request(formula, ip = "198.51.100.10", route = "/formulaToSvg") {
    const response = await fetch(`${baseUrl}${route}?formula=${encodeURIComponent(formula)}`, {
      headers: { "X-Forwarded-For": ip },
    });
    return { status: response.status, headers: response.headers, body: await response.text() };
  }

  try {
    await t.test("900 distinct formulas, then 900 cached requests, in batches of 10", async () => {
      const start = performance.now();
      for (let pass = 0; pass < 2; pass += 1) {
        for (let question = 0; question < 90; question += 1) {
          const results = await Promise.all(Array.from({ length: 10 }, (_, index) => {
            const number = question * 10 + index;
            return request(`\\frac{x_{${number}}+${number}}{2}=y^{2}`);
          }));
          for (const result of results) {
            assert.equal(result.status, 200, result.body);
            assert.match(result.body, /^<svg\b/);
            assert.match(result.headers.get("content-type"), /image\/svg\+xml/);
            assert.equal(result.headers.get("ratelimit-limit"), "6000");
            assert.equal(result.headers.get("x-formula-cache"), pass === 0 ? "MISS" : "MEMORY");
            if (pass === 0) assert.equal(result.headers.get("formula-renderlimit-limit"), "1200");
            else assert.equal(result.headers.get("formula-renderlimit-limit"), null);
          }
        }
        t.diagnostic(`${pass === 0 ? "Cold" : "Cold + warm"} 900-formula run: ${Math.round(performance.now() - start)} ms`);
      }
    });

    await t.test("concurrent identical formulas are rendered once across service instances", async () => {
      let renders = 0;
      const results = await Promise.all(Array.from({ length: 50 }, () =>
        new FormulaToSvgService().formulaToSvg("\\sqrt{1234567}", () => { renders += 1; })));
      assert.equal(renders, 1);
      assert.equal(results.filter((result) => result.cache === "MISS").length, 1);
      assert.equal(results.filter((result) => result.cache === "COALESCED").length, 49);
      assert.equal(new Set(results.map((result) => result.svg)).size, 1);
    });

    await t.test("a fresh process reads the persisted SVG without rendering", async () => {
      const { stdout } = await execute(process.execPath, ["--input-type=module", "-e", `
        import { FormulaToSvgService } from ${JSON.stringify(new URL("../dist/services/formulaToSvgService.js", import.meta.url).href)};
        const result = await new FormulaToSvgService().formulaToSvg("\\\\sqrt{1234567}", () => { throw new Error("Unexpected render"); });
        console.log(JSON.stringify(result));
      `], { env: process.env });
      assert.equal(JSON.parse(stdout).cache, "DISK");
    });

    await t.test("render quota rejects new work but permits cached SVGs", async () => {
      const original = config.SECURITY.FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS;
      config.SECURITY.FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS = 2;
      try {
        assert.equal((await request("quota_1", "198.51.100.11")).status, 200);
        assert.equal((await request("quota_2", "198.51.100.11")).status, 200);
        const rejected = await request("quota_3", "198.51.100.11");
        assert.equal(rejected.status, 429);
        assert.ok(Number(rejected.headers.get("retry-after")) > 0);
        assert.equal(rejected.headers.get("formula-renderlimit-remaining"), "0");
        const cached = await request("quota_1", "198.51.100.11");
        assert.equal(cached.status, 200);
        assert.equal(cached.headers.get("x-formula-cache"), "MEMORY");
        assert.equal(cached.headers.get("formula-renderlimit-limit"), null);
        // The render budget is per IP; a different caller may generate the missing formula.
        assert.equal((await request("quota_3", "198.51.100.12")).status, 200);
      } finally {
        config.SECURITY.FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS = original;
      }
    });

    await t.test("cached reads still respect the overall request budget and path aliases", async () => {
      const original = config.SECURITY.FORMULA_RATE_LIMIT_MAX_REQUESTS;
      config.SECURITY.FORMULA_RATE_LIMIT_MAX_REQUESTS = 2;
      try {
        assert.equal((await request("quota_1", "198.51.100.13")).status, 200);
        assert.equal((await request("quota_1", "198.51.100.13", "/FORMULATOSVG/")).status, 200);
        const rejected = await request("quota_1", "198.51.100.13");
        assert.equal(rejected.status, 429);
        assert.equal(rejected.headers.get("ratelimit-remaining"), "0");
        assert.ok(Number(rejected.headers.get("retry-after")) > 0);
      } finally {
        config.SECURITY.FORMULA_RATE_LIMIT_MAX_REQUESTS = original;
      }
    });

    await t.test("queue overload stays 503, duplicate work joins, and the queue recovers", async (subtest) => {
      const original = config.FORMULA.MAX_PENDING_RENDERS;
      config.FORMULA.MAX_PENDING_RENDERS = 1;
      const service = new FormulaToSvgService();
      let release;
      let started;
      const gate = new Promise((resolve) => { release = resolve; });
      const running = new Promise((resolve) => { started = resolve; });
      subtest.mock.method(service, "render", async () => {
        started();
        await gate;
        return '<svg xmlns="http://www.w3.org/2000/svg"></svg>';
      });
      subtest.mock.method(console, "error", () => {});
      const first = service.formulaToSvg("queue-first");
      await running;
      const duplicate = service.formulaToSvg("queue-first", () => assert.fail("Duplicate render"));
      try {
        const rejected = await request("queue-overflow");
        assert.equal(rejected.status, 503);
        assert.equal(rejected.headers.get("retry-after"), "1");
        assert.equal(rejected.headers.get("cache-control"), "no-store");
      } finally {
        release();
        await Promise.all([first, duplicate]);
        config.FORMULA.MAX_PENDING_RENDERS = original;
      }
      assert.equal((await request("queue-overflow")).status, 200);
    });

    await t.test("invalid inputs do not poison the queue; literal plus remains compatible", async () => {
      for (const query of ["", "?formula=%", `?formula=${encodeURIComponent("\\frac{")}`]) {
        const response = await fetch(`${baseUrl}/formulaToSvg${query}`);
        assert.equal(response.status, 400);
        await response.text();
      }
      const plain = await fetch(`${baseUrl}/formulaToSvg?formula=a+b`);
      assert.equal(plain.status, 200);
      const svg = await plain.text();
      const encoded = await request("a+b");
      assert.equal(encoded.status, 200);
      assert.equal(encoded.body, svg);
      for (const formula of ["\\text{中文}+1", "\\ce{H2O}", "\\sum_{i=1}^{n}i"]) {
        assert.equal((await request(formula)).status, 200);
      }
    });

    await t.test("cache eviction, disk reuse, expiry and disk capacity", async () => {
      const cacheDirectory = path.join(directory, "eviction");
      const options = {
        directory: cacheDirectory, ttlMs: 60_000, memoryMaxBytes: 12,
        diskMaxBytes: 24, maxEntries: 2, maxEntryBytes: 12,
      };
      const cache = new FormulaSvgCache(options);
      const keys = ["a", "b", "c"].map((value) => createHash("sha256").update(value).digest("hex"));
      await cache.set(keys[0], "<svg>a</svg>");
      await cache.set(keys[1], "<svg>b</svg>");
      assert.equal((await cache.get(keys[1])).cache, "MEMORY");
      assert.equal((await cache.get(keys[0])).cache, "DISK");
      await cache.set(keys[2], "<svg>c</svg>");
      await cache.maintain(true);
      const files = await readdir(cacheDirectory);
      assert.ok(files.length <= 2);
      assert.ok((await Promise.all(files.map((file) => stat(path.join(cacheDirectory, file)))))
        .reduce((bytes, info) => bytes + info.size, 0) <= 24);
      const expiredFile = files[0];
      await utimes(path.join(cacheDirectory, expiredFile), new Date(0), new Date(0));
      assert.equal(await new FormulaSvgCache(options).get(expiredFile.slice(0, -4)), undefined);
      await cache.maintain(true);
      assert.ok(!(await readdir(cacheDirectory)).includes(expiredFile));
    });

    await t.test("unwritable cache directory falls back to memory", async (subtest) => {
      const blockedDirectory = path.join(directory, "not-a-directory");
      await writeFile(blockedDirectory, "file");
      subtest.mock.method(console, "warn", () => {});
      const cache = new FormulaSvgCache({
        directory: blockedDirectory, ttlMs: 60_000, memoryMaxBytes: 100,
        diskMaxBytes: 100, maxEntries: 2, maxEntryBytes: 100,
      });
      const key = createHash("sha256").update("fallback").digest("hex");
      await cache.set(key, "<svg/>");
      assert.deepEqual(await cache.get(key), { svg: "<svg/>", cache: "MEMORY" });
    });
  } finally {
    server.closeAllConnections();
    await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
    await rm(directory, { recursive: true, force: true });
  }
});
