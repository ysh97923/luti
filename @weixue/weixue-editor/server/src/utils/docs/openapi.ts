import {
  getControllerApiMetadata,
  getMethodApiMetadata,
  type ApiResponseOptions,
  type OpenApiSchema,
} from "../../decorators/api.js";
import {
  getControllerPrefix,
  getRouteDefinitions,
  joinPaths,
  type ControllerConstructor,
} from "../../decorators/route.js";

export interface CreateOpenApiSpecOptions {
  title: string;
  version: string;
  description?: string;
  servers?: Array<{
    url: string;
    description?: string;
  }>;
}

const commonSchemas: Record<string, OpenApiSchema> = {
  ApiResponse: {
    type: "object",
    required: ["code", "message", "data", "success"],
    properties: {
      code: { type: "integer", example: 0 },
      message: { type: "string", example: "success" },
      data: { nullable: true },
      success: { type: "boolean", example: true },
    },
  },
  ErrorResponse: {
    type: "object",
    required: ["code", "message", "data", "success"],
    properties: {
      code: { type: "integer", example: 400 },
      message: { type: "string", example: "text must be a string" },
      data: { nullable: true, example: null },
      success: { type: "boolean", example: false },
    },
  },
};

function createSuccessResponseSchema(dataSchema?: OpenApiSchema): OpenApiSchema {
  if (!dataSchema) return { $ref: "#/components/schemas/ApiResponse" };

  return {
    allOf: [
      { $ref: "#/components/schemas/ApiResponse" },
      {
        type: "object",
        properties: {
          data: dataSchema,
        },
      },
    ],
  };
}

function createResponse(response: ApiResponseOptions) {
  const isSuccess = response.status >= 200 && response.status < 300;
  const schema =
    response.schema ||
    (isSuccess
      ? createSuccessResponseSchema(response.dataSchema)
      : { $ref: "#/components/schemas/ErrorResponse" });

  return {
    description: response.description,
    content: {
      [response.mediaType || "application/json"]: {
        schema,
      },
    },
  };
}

function defaultTagName(ControllerClass: ControllerConstructor): string {
  return ControllerClass.name.replace(/Controller$/, "") || "Default";
}

export function createOpenApiSpec(
  controllers: ControllerConstructor[],
  options: CreateOpenApiSpecOptions,
) {
  const tags = new Map<string, { name: string; description?: string }>();
  const schemas: Record<string, OpenApiSchema> = { ...commonSchemas };
  const paths: Record<string, Record<string, unknown>> = {};

  controllers.forEach((ControllerClass) => {
    const prefix = getControllerPrefix(ControllerClass);
    const routes = getRouteDefinitions(ControllerClass.prototype);
    const controllerApi = getControllerApiMetadata(ControllerClass);
    const controllerTags = controllerApi.tags.length
      ? controllerApi.tags
      : [{ name: defaultTagName(ControllerClass) }];

    Object.assign(schemas, controllerApi.schemas);
    controllerTags.forEach((tag) => tags.set(tag.name, tag));

    routes.forEach((route) => {
      const methodApi = getMethodApiMetadata(ControllerClass.prototype, route.propertyKey);
      const operationTags = methodApi.operation?.tags || controllerTags.map((tag) => tag.name);
      const routePath = joinPaths(prefix, route.path);
      const routeItem = paths[routePath] || {};
      const responses = methodApi.responses.length
        ? methodApi.responses
        : [{ status: 200, description: "请求成功" }];

      routeItem[route.method] = {
        tags: operationTags,
        summary: methodApi.operation?.summary || String(route.propertyKey),
        ...(methodApi.operation?.description
          ? { description: methodApi.operation.description }
          : {}),
        ...(methodApi.body
          ? {
              requestBody: {
                required: methodApi.body.required !== false,
                content: {
                  "application/json": {
                    schema: methodApi.body.schema,
                    ...(methodApi.body.examples ? { examples: methodApi.body.examples } : {}),
                  },
                },
              },
            }
          : {}),
        responses: responses.reduce<Record<string, unknown>>((acc, response) => {
          acc[String(response.status)] = createResponse(response);
          return acc;
        }, {}),
      };

      paths[routePath] = routeItem;
    });
  });

  return {
    openapi: "3.0.0",
    info: {
      title: options.title,
      version: options.version,
      ...(options.description ? { description: options.description } : {}),
    },
    ...(options.servers ? { servers: options.servers } : {}),
    tags: Array.from(tags.values()),
    paths,
    components: {
      schemas,
    },
  };
}
