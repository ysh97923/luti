import { readFile, readdir } from "node:fs/promises";
import { createServer } from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const serverRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const distRoot = path.join(serverRoot, "dist");
const forbiddenBuildPatterns = [
  "node-knife4j-ui",
  "registerApiDocs",
  "/v3/api-docs",
  "swagger.json",
  "utils/docs/knife4j",
  "decorators/api.js",
  "editorOpenApiSchemas",
  "registerApiMetadata",
];
const forbiddenProductionDependencies = ["node-knife4j-ui", "koa-mount", "koa-static"];

const packageJson = JSON.parse(await readFile(path.join(serverRoot, "package.json"), "utf8"));
for (const dependency of forbiddenProductionDependencies) {
  if (packageJson.dependencies?.[dependency]) {
    throw new Error(`${dependency} must not be a production dependency`);
  }
}

const distFiles = await listFiles(distRoot);
for (const file of distFiles) {
  const content = await readFile(file, "utf8");
  for (const pattern of forbiddenBuildPatterns) {
    if (content.includes(pattern)) {
      throw new Error(`Production build contains forbidden API-doc pattern ${pattern} in ${file}`);
    }
  }
}

process.env.NODE_ENV = "production";
process.env.REQUIRE_API_AUTH = "true";
process.env.API_AUTH_TOKEN = "production-verification-token-32-characters";
process.env.TRUST_PROXY = "false";

const { createApp } = await import("../dist/app.js");
const { assertStartupConfig } = await import("../dist/config/validate-config.js");
assertStartupConfig();
const app = createApp();
const server = createServer(app.callback());
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));

try {
  const address = server.address();
  if (!address || typeof address === "string") throw new Error("Could not determine test server address");
  const baseUrl = `http://127.0.0.1:${address.port}`;

  const health = await fetch(`${baseUrl}/api/editor/health`);
  assertEqual(health.status, 200, "health status");
  assertEqual(health.headers.get("x-content-type-options"), "nosniff", "security header");
  const healthBody = await health.json();
  assertEqual(healthBody.data?.version, packageJson.version, "health version");

  const unauthenticated = await fetch(`${baseUrl}/api/editor/convert/plain-text`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: "test" }),
  });
  assertEqual(unauthenticated.status, 401, "unauthenticated API status");

  const authenticated = await fetch(`${baseUrl}/api/editor/convert/plain-text`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.API_AUTH_TOKEN}`,
      "Content-Type": "application/json",
      Origin: "https://editor.example.com",
    },
    body: JSON.stringify({ text: "test" }),
  });
  assertEqual(authenticated.status, 200, "authenticated API status");
  assertEqual(
    authenticated.headers.get("access-control-allow-origin"),
    null,
    "application access-control response header",
  );

  const invalidTarget = await fetch(`${baseUrl}/api/editor/convert/plain-text`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${process.env.API_AUTH_TOKEN}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text: "test", target: "invalid" }),
  });
  assertEqual(invalidTarget.status, 400, "invalid target status");

  const docs = await fetch(`${baseUrl}/doc/`, {
    headers: { Authorization: `Bearer ${process.env.API_AUTH_TOKEN}` },
  });
  assertEqual(docs.status, 404, "production docs status");

  const openApi = await fetch(`${baseUrl}/openapi.json`, {
    headers: { Authorization: `Bearer ${process.env.API_AUTH_TOKEN}` },
  });
  assertEqual(openApi.status, 404, "production OpenAPI status");
} finally {
  await new Promise((resolve, reject) => server.close((error) => error ? reject(error) : resolve()));
}

console.log("Production build verification passed: docs excluded, auth/headers active, no access-control response header.");

async function listFiles(directory) {
  const entries = await readdir(directory, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const entryPath = path.join(directory, entry.name);
    if (entry.isDirectory()) files.push(...await listFiles(entryPath));
    else if (entry.isFile() && entry.name.endsWith(".js")) files.push(entryPath);
  }
  return files;
}

function assertEqual(actual, expected, label) {
  if (actual !== expected) {
    throw new Error(`${label}: expected ${JSON.stringify(expected)}, received ${JSON.stringify(actual)}`);
  }
}
