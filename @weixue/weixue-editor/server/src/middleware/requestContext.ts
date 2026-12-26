import { randomUUID } from "node:crypto";
import type { Context, Next } from "koa";

export async function requestContext(ctx: Context, next: Next): Promise<void> {
  const requestId = randomUUID();
  const startedAt = Date.now();
  ctx.state.requestId = requestId;
  ctx.set("X-Request-ID", requestId);

  try {
    await next();
  } finally {
    const entry = {
      level: "info",
      event: "http_request",
      requestId,
      method: ctx.method,
      path: ctx.path,
      status: ctx.status,
      durationMs: Date.now() - startedAt,
      ip: ctx.ip,
    };
    console.log(JSON.stringify(entry));
  }
}
