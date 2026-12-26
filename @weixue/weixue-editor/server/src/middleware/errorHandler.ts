import type { Context, Next } from "koa";
import { ApiCode, failure } from "../utils/http/apiResponse.js";
import { HttpError } from "../utils/http/httpError.js";

interface KoaHttpError extends Error {
  status?: number;
  statusCode?: number;
  code?: number;
  expose?: boolean;
}

export async function errorHandler(ctx: Context, next: Next): Promise<void> {
  try {
    await next();
  } catch (error) {
    const err = error as KoaHttpError;
    const candidateStatus = err.status || err.statusCode || 500;
    const status = candidateStatus >= 400 && candidateStatus <= 599 ? candidateStatus : 500;
    const code = err instanceof HttpError
      ? err.code
      : typeof err.code === "number"
        ? err.code
        : ApiCode.InternalError;

    ctx.status = status;
    ctx.body = failure(
      status >= 500 && !err.expose ? "Internal server error" : err.message,
      code,
    );

    if (status >= 500) {
      ctx.app.emit("error", err, ctx);
    }
  }
}
