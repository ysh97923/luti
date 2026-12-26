import { envBoolean, envInteger, envList, envString } from "./env.js";

const NODE_ENV = envString("NODE_ENV", "development");
const IS_PRODUCTION = NODE_ENV === "production";

const baseConfig = {
  APP_VERSION: "1.0.0",

  SERVER: {
    NODE_ENV,
    IS_PRODUCTION,
    HOST: envString("HOST", "0.0.0.0"),
    PORT: envInteger("PORT", 7003),
    TRUST_PROXY: envBoolean("TRUST_PROXY", false),
    BODY_JSON_LIMIT: envString("BODY_JSON_LIMIT", "1mb"),
    REQUEST_TIMEOUT_MS: envInteger("REQUEST_TIMEOUT_MS", 120_000, 1_000),
    HEADERS_TIMEOUT_MS: envInteger("HEADERS_TIMEOUT_MS", 15_000, 1_000),
    KEEP_ALIVE_TIMEOUT_MS: envInteger("KEEP_ALIVE_TIMEOUT_MS", 5_000, 1_000),
    SHUTDOWN_TIMEOUT_MS: envInteger("SHUTDOWN_TIMEOUT_MS", 15_000, 1_000),
  },

  SECURITY: {
    REQUIRE_API_AUTH: envBoolean("REQUIRE_API_AUTH", IS_PRODUCTION),
    API_AUTH_TOKEN: envString("API_AUTH_TOKEN"),
    RATE_LIMIT_WINDOW_MS: envInteger("RATE_LIMIT_WINDOW_MS", 60_000, 1_000),
    RATE_LIMIT_MAX_REQUESTS: envInteger("RATE_LIMIT_MAX_REQUESTS", 120),
    FORMULA_RATE_LIMIT_MAX_REQUESTS: envInteger("FORMULA_RATE_LIMIT_MAX_REQUESTS", 6_000),
    FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS: envInteger("FORMULA_RENDER_RATE_LIMIT_MAX_REQUESTS", 1_200),
  },

  FORMULA: {
    CACHE_DIR: envString("FORMULA_CACHE_DIR", ".cache/formula-svg"),
    CACHE_TTL_MS: envInteger("FORMULA_CACHE_TTL_MS", 7 * 24 * 60 * 60 * 1_000),
    CACHE_MEMORY_MAX_BYTES: envInteger("FORMULA_CACHE_MEMORY_MAX_BYTES", 64 * 1024 * 1024),
    CACHE_DISK_MAX_BYTES: envInteger("FORMULA_CACHE_DISK_MAX_BYTES", 256 * 1024 * 1024),
    CACHE_MAX_ENTRIES: envInteger("FORMULA_CACHE_MAX_ENTRIES", 5_000),
    CACHE_MAX_ENTRY_BYTES: envInteger("FORMULA_CACHE_MAX_ENTRY_BYTES", 1024 * 1024),
    MAX_PENDING_RENDERS: envInteger("FORMULA_MAX_PENDING_RENDERS", 1_000),
  },

  LIMITS: {
    CONVERSION_MAX_CHARACTERS: envInteger("CONVERSION_MAX_CHARACTERS", 500_000),
    FEISHU_MAX_BLOCKS: envInteger("FEISHU_MAX_BLOCKS", 5_000),
    FEISHU_MAX_ASSETS: envInteger("FEISHU_MAX_ASSETS", 100),
    FEISHU_MAX_ASSET_BYTES: envInteger("FEISHU_MAX_ASSET_BYTES", 25 * 1024 * 1024),
  },

  OSS: {
    REGION: envString("OSS_REGION", "cn-shenzhen"),
    ENDPOINT: envString("OSS_ENDPOINT", "oss-cn-shenzhen.aliyuncs.com"),
    ACCESS_KEY_ID: envString("OSS_ACCESS_KEY_ID"),
    ACCESS_KEY_SECRET: envString("OSS_ACCESS_KEY_SECRET"),
    BUCKET: envString("OSS_BUCKET", "weixue-hkschool"),
    PREFIX: envString("OSS_PREFIX", "storage/school-image2/hk_international_school"),
    PUBLIC_BASE_URL: envString("OSS_PUBLIC_BASE_URL"),
  },

  FEISHU_CONFIG: {
    APP_ID: envString("FEISHU_APP_ID"),
    APP_SECRET: envString("FEISHU_APP_SECRET"),
    ALLOWED_HOST_SUFFIXES: envList("FEISHU_ALLOWED_HOST_SUFFIXES", [
      ".feishu.cn",
      ".larksuite.com",
    ]),
  },
} as const;

export default baseConfig;
