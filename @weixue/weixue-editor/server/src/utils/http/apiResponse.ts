export enum ApiCode {
  Success = 0,
  BadRequest = 400,
  Unauthorized = 401,
  Forbidden = 403,
  NotFound = 404,
  TooManyRequests = 429,
  InternalError = 500,
}

export interface ApiResponse<T = unknown> {
  code: ApiCode | number;
  message: string;
  data: T | null;
  success: boolean;
}

export function success<T>(data: T, message = "success"): ApiResponse<T> {
  return {
    code: ApiCode.Success,
    message,
    data,
    success: true,
  };
}

export function failure(
  message: string,
  code: ApiCode | number = ApiCode.InternalError,
): ApiResponse<null> {
  return {
    code,
    message,
    data: null,
    success: false,
  };
}

export function isApiResponse(value: unknown): value is ApiResponse {
  if (!value || typeof value !== "object") return false;
  const response = value as Partial<ApiResponse>;
  return (
    typeof response.success === "boolean" &&
    typeof response.code === "number" &&
    typeof response.message === "string" &&
    "data" in response
  );
}
