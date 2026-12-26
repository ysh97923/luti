import type Koa from "koa";
import mount from "koa-mount";
import serve from "koa-static";
import baseConfig from "./config/base-config.js";
import type { ControllerConstructor } from "./decorators/route.js";
import { createOpenApiMiddleware } from "./middleware/openapi.js";
import { createKnife4jDoc } from "./utils/docs/knife4j.js";
import { createOpenApiSpec } from "./utils/docs/openapi.js";
import { registerApiMetadata } from "./docs/registerApiMetadata.js";

export function registerApiDocs(app: Koa, controllers: ControllerConstructor[]): void {
  if (baseConfig.SERVER.IS_PRODUCTION) {
    throw new Error("API documentation must not be enabled in production");
  }

  registerApiMetadata();

  const openApiSpec = createOpenApiSpec(controllers, {
    title: "Weixue Editor Server API",
    version: baseConfig.APP_VERSION,
    description: "微学编辑器服务端接口文档",
    servers: [{ url: "/", description: "当前服务" }],
  });
  const knife4jDoc = createKnife4jDoc(openApiSpec, "Weixue Editor API");

  app.use(createOpenApiMiddleware(openApiSpec));
  app.use(knife4jDoc.serveKoa("/doc"));
  app.use(knife4jDoc.serveKoaRootServices("/doc"));
  app.use(mount("/doc", serve(knife4jDoc.getKnife4jUiPath(), { index: "index.html" })));
}
