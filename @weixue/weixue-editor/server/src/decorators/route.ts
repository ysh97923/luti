import Router from "@koa/router";
import type { Context, Middleware, Next } from "koa";
import { isApiResponse, success } from "../utils/http/apiResponse.js";

type HttpMethod = "get" | "post" | "put" | "patch" | "delete";
export type ControllerConstructor = new () => object;

export interface RouteDefinition {
  method: HttpMethod;
  path: string;
  propertyKey: string | symbol;
  middlewares: Middleware[];
}

const controllerPrefixes = new WeakMap<Function, string>();
const routeDefinitions = new WeakMap<object, RouteDefinition[]>();

export function normalizePath(path: string): string {
  const normalized = `/${path || ""}`.replace(/\/+/g, "/");
  return normalized.length > 1 ? normalized.replace(/\/$/, "") : normalized;
}

export function joinPaths(prefix: string, path: string): string {
  return normalizePath(`${normalizePath(prefix)}/${normalizePath(path)}`);
}

export function Controller(prefix = ""): ClassDecorator {
  return (target) => {
    controllerPrefixes.set(target, normalizePath(prefix));
  };
}

function routeDecorator(method: HttpMethod) {
  return (path = "", ...middlewares: Middleware[]): MethodDecorator => {
    return (target, propertyKey) => {
      const routes = routeDefinitions.get(target) || [];
      routes.push({
        method,
        path: normalizePath(path),
        propertyKey,
        middlewares,
      });
      routeDefinitions.set(target, routes);
    };
  };
}

export const Get = routeDecorator("get");
export const Post = routeDecorator("post");
export const Put = routeDecorator("put");
export const Patch = routeDecorator("patch");
export const Delete = routeDecorator("delete");

export function getControllerPrefix(ControllerClass: Function): string {
  return controllerPrefixes.get(ControllerClass) || "";
}

export function getRouteDefinitions(controllerPrototype: object): RouteDefinition[] {
  return routeDefinitions.get(controllerPrototype) || [];
}

export function createRouter(controllers: ControllerConstructor[]): Router {
  const router = new Router();

  controllers.forEach((ControllerClass) => {
    const instance = new ControllerClass();
    const prefix = controllerPrefixes.get(ControllerClass) || "";
    const routes = routeDefinitions.get(ControllerClass.prototype) || [];

    routes.forEach((route) => {
      const handler = (instance as Record<PropertyKey, unknown>)[route.propertyKey];
      if (typeof handler !== "function") {
        throw new Error(`Route handler ${String(route.propertyKey)} is not a function.`);
      }

      const register = router[route.method].bind(router) as (
        path: string,
        ...middleware: Middleware[]
      ) => Router;

      register(joinPaths(prefix, route.path), ...route.middlewares, async (ctx: Context, next: Next) => {
        const result = await handler.call(instance, ctx, next);
        if (result !== undefined && ctx.body === undefined) {
          ctx.body = isApiResponse(result) ? result : success(result);
        }
      });
    });
  });

  return router;
}
