import type { Context, Next } from "koa";
import baseConfig from "../config/base-config.js";
import { tooManyRequests } from "../utils/http/httpError.js";

interface RateLimitEntry {
  count: number;
  resetAt: number;
}

const MAX_TRACKED_CLIENTS = 10_000;
const entries = new Map<string, RateLimitEntry>();
let lastCleanupAt = 0;

export async function rateLimit(ctx: Context, next: Next): Promise<void> {
  if (ctx.path === "/api/editor/health") {
    await next();
    return;
  }

  const isFormula = /^\/formulaToSvg\/?$/i.test(ctx.path);
  const limit = isFormula
    ? baseConfig.SECURITY.FORMULA_RATE_LIMIT_MAX_REQUESTS
    : baseConfig.SECURITY.RATE_LIMIT_MAX_REQUESTS;
  consumeRateLimit(ctx, isFormula ? "formula" : "api", limit);
  await next();
}

// Called only after a cache miss, once per distinct in-flight formula.
export function limitFormulaRender(ctx: Context): void {
  consumeRateLimit(
    ctx,
    "formula-render",
    baseConfig.SECURITY.FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS,
    "Formula-RenderLimit",
  );
}

function consumeRateLimit(ctx: Context, bucket: string, limit: number, headerPrefix = "RateLimit"): void {
  const now = Date.now();
  cleanupExpiredEntries(now);
  const key = `${bucket}:${ctx.ip}`;
  const current = entries.get(key);
  const entry = !current || current.resetAt <= now
    ? { count: 0, resetAt: now + baseConfig.SECURITY.RATE_LIMIT_WINDOW_MS }
    : current;

  entry.count += 1;
  entries.set(key, entry);

  const resetSeconds = Math.max(1, Math.ceil((entry.resetAt - now) / 1_000));
  ctx.set(`${headerPrefix}-Limit`, String(limit));
  ctx.set(`${headerPrefix}-Remaining`, String(Math.max(0, limit - entry.count)));
  ctx.set(`${headerPrefix}-Reset`, String(resetSeconds));

  if (entry.count > limit) {
    ctx.set("Retry-After", String(resetSeconds));
    tooManyRequests(bucket === "formula-render" ? "Too many new formula renders" : "Too many requests");
  }
}

function cleanupExpiredEntries(now: number): void {
  if (
    entries.size < MAX_TRACKED_CLIENTS
    && now - lastCleanupAt < baseConfig.SECURITY.RATE_LIMIT_WINDOW_MS
  ) {
    return;
  }

  for (const [key, entry] of entries) {
    if (entry.resetAt <= now) entries.delete(key);
  }

  while (entries.size >= MAX_TRACKED_CLIENTS) {
    const oldestKey = entries.keys().next().value as string | undefined;
    if (!oldestKey) break;
    entries.delete(oldestKey);
  }
  lastCleanupAt = now;
}
