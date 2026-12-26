import Koa from "koa";
import bodyParser from "koa-bodyparser";
import baseConfig from "./config/base-config.js";
import { EditorController } from "./controllers/editorController.js";
import { FormulaController } from "./controllers/formulaController.js";
import { createRouter, type ControllerConstructor } from "./decorators/route.js";
import { errorHandler } from "./middleware/errorHandler.js";
import { rateLimit } from "./middleware/rateLimit.js";
import { requestContext } from "./middleware/requestContext.js";
import { apiAuthentication, securityHeaders } from "./middleware/security.js";
import { failure, ApiCode } from "./utils/http/apiResponse.js";

export interface CreateAppOptions {
  beforeRoutes?: (app: Koa, controllers: ControllerConstructor[]) => void;
}

export function createApp(options: CreateAppOptions = {}): Koa {
  const app = new Koa();
  const controllers = [EditorController, FormulaController];
  const router = createRouter(controllers);

  app.proxy = baseConfig.SERVER.TRUST_PROXY;
  app.use(requestContext);
  app.use(errorHandler);
  app.use(securityHeaders);
  app.use(rateLimit);
  app.use(apiAuthentication);
  app.use(
    bodyParser({
      enableTypes: ["json"],
      jsonLimit: baseConfig.SERVER.BODY_JSON_LIMIT,
      strict: true,
    }),
  );

  options.beforeRoutes?.(app, controllers);

  app.use(router.routes());
  app.use(router.allowedMethods());
  app.use(async (ctx) => {
    if (ctx.status === 404 && ctx.body === undefined) {
      ctx.status = 404;
      ctx.body = failure("Not found", ApiCode.NotFound);
    }
  });

  app.on("error", (error, ctx) => {
    console.error(JSON.stringify({
      level: "error",
      event: "request_error",
      requestId: ctx?.state?.requestId,
      method: ctx?.method,
      path: ctx?.path,
      error: error instanceof Error ? error.message : String(error),
      stack: baseConfig.SERVER.IS_PRODUCTION
        ? undefined
        : error instanceof Error
          ? error.stack
          : undefined,
    }));
  });

  return app;
}
