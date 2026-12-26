import type { Context, Next } from "koa";

const OPENAPI_PATHS = new Set([
  "/v3/api-docs",
  "/openapi.json",
  "/swagger.json",
  "/doc/swagger.json",
  "/doc/doc/swagger.json",
]);

const SERVICES_PATHS = new Set([
  "/services.json",
  "/doc/services.json",
]);

export function createOpenApiMiddleware(openApiSpec: object) {
  return async function openApiMiddleware(ctx: Context, next: Next): Promise<void> {
    if (OPENAPI_PATHS.has(ctx.path)) {
      ctx.body = openApiSpec;
      return;
    }

    if (SERVICES_PATHS.has(ctx.path)) {
      ctx.body = [
        {
          name: "Weixue Editor API",
          url: "swagger.json",
          location: "swagger.json",
          swaggerVersion: "3.0.0",
        },
      ];
      return;
    }

    if (ctx.path === "/doc.html") {
      ctx.redirect("/doc/");
      return;
    }

    await next();
  };
}
