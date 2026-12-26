import baseConfig from "./base-config.js";

export function assertStartupConfig(): void {
  if (baseConfig.SERVER.PORT > 65_535) {
    throw new Error("PORT must not exceed 65535");
  }

  if (baseConfig.SECURITY.REQUIRE_API_AUTH && baseConfig.SECURITY.API_AUTH_TOKEN.length < 32) {
    throw new Error("API_AUTH_TOKEN must contain at least 32 characters when authentication is required");
  }
}
