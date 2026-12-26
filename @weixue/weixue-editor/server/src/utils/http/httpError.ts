import { ApiCode } from "./apiResponse.js";

export class HttpError extends Error {
  readonly status: number;
  readonly code: ApiCode | number;
  readonly expose = true;

  constructor(status: number, message: string, code: ApiCode | number = status) {
    super(message);
    this.name = "HttpError";
    this.status = status;
    this.code = code;
  }
}

export function badRequest(message: string): never {
  throw new HttpError(400, message, ApiCode.BadRequest);
}

export function unauthorized(message = "Unauthorized"): never {
  throw new HttpError(401, message, ApiCode.Unauthorized);
}

export function forbidden(message = "Forbidden"): never {
  throw new HttpError(403, message, ApiCode.Forbidden);
}

export function notFound(message = "Not found"): never {
  throw new HttpError(404, message, ApiCode.NotFound);
}

export function tooManyRequests(message = "Too many requests"): never {
  throw new HttpError(429, message, ApiCode.TooManyRequests);
}
