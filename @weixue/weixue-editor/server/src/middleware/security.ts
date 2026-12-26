import { createHash, timingSafeEqual } from "node:crypto";
import type { Context, Next } from "koa";
import baseConfig from "../config/base-config.js";
import { unauthorized } from "../utils/http/httpError.js";

const HEALTH_PATH = "/api/editor/health";
const API_DOCUMENTATION_CSP = [
  "default-src 'none'",
  "script-src 'self'",
  "style-src 'self' 'unsafe-inline'",
  "font-src 'self' data:",
  "img-src 'self' data: blob:",
  "connect-src 'self'",
  "worker-src 'self' blob:",
  "frame-ancestors 'none'",
  "base-uri 'self'",
  "form-action 'self'",
].join("; ");
const API_CSP = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'";

export async function securityHeaders(ctx: Context, next: Next): Promise<void> {
  ctx.set("X-Content-Type-Options", "nosniff");
  ctx.set("X-Frame-Options", "DENY");
  ctx.set("Referrer-Policy", "no-referrer");
  ctx.set("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  ctx.set(
    "Content-Security-Policy",
    isDevelopmentDocumentationPath(ctx.path) ? API_DOCUMENTATION_CSP : API_CSP,
  );
  ctx.set("Cache-Control", "no-store");
  if (ctx.secure) {
    ctx.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  }
  await next();
}

function isDevelopmentDocumentationPath(path: string): boolean {
  return !baseConfig.SERVER.IS_PRODUCTION
    && (path === "/doc" || path === "/doc.html" || path.startsWith("/doc/"));
}

export async function apiAuthentication(ctx: Context, next: Next): Promise<void> {
  if (
    !baseConfig.SECURITY.REQUIRE_API_AUTH
    || ctx.method === "GET"
    || ctx.path === HEALTH_PATH
  ) {
    await next();
    return;
  }

  const authorization = ctx.get("Authorization");
  const candidate = authorization.startsWith("Bearer ") ? authorization.slice(7) : "";
  if (!candidate || !secureEqual(candidate, baseConfig.SECURITY.API_AUTH_TOKEN)) {
    ctx.set("WWW-Authenticate", "Bearer");
    unauthorized();
  }

  await next();
}

function secureEqual(left: string, right: string): boolean {
  const leftHash = createHash("sha256").update(left).digest();
  const rightHash = createHash("sha256").update(right).digest();
  return timingSafeEqual(leftHash, rightHash);
}
