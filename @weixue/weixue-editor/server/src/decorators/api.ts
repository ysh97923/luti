export interface OpenApiSchema {
  [key: string]: unknown;
}

export interface ApiTag {
  name: string;
  description?: string;
}

export interface ApiBodyOptions {
  required?: boolean;
  schema: OpenApiSchema;
  examples?: Record<string, unknown>;
}

export interface ApiOperationOptions {
  summary: string;
  description?: string;
  tags?: string[];
}

export interface ApiResponseOptions {
  status: number;
  description: string;
  mediaType?: string;
  schema?: OpenApiSchema;
  dataSchema?: OpenApiSchema;
}

export interface ControllerApiMetadata {
  tags: ApiTag[];
  schemas: Record<string, OpenApiSchema>;
}

export interface MethodApiMetadata {
  operation?: ApiOperationOptions;
  body?: ApiBodyOptions;
  responses: ApiResponseOptions[];
}

const controllerApiMetadata = new WeakMap<Function, ControllerApiMetadata>();
const methodApiMetadata = new WeakMap<object, Map<PropertyKey, MethodApiMetadata>>();

function normalizeTag(tag: string | ApiTag): ApiTag {
  return typeof tag === "string" ? { name: tag } : tag;
}

function getOrCreateControllerMetadata(target: Function): ControllerApiMetadata {
  const current = controllerApiMetadata.get(target);
  if (current) return current;

  const next: ControllerApiMetadata = {
    tags: [],
    schemas: {},
  };
  controllerApiMetadata.set(target, next);
  return next;
}

function getOrCreateMethodMetadata(target: object, propertyKey: PropertyKey): MethodApiMetadata {
  const methods = methodApiMetadata.get(target) || new Map<PropertyKey, MethodApiMetadata>();
  const current = methods.get(propertyKey);
  if (current) return current;

  const next: MethodApiMetadata = {
    responses: [],
  };
  methods.set(propertyKey, next);
  methodApiMetadata.set(target, methods);
  return next;
}

export function ApiTags(...tags: Array<string | ApiTag>): ClassDecorator {
  return (target) => {
    const metadata = getOrCreateControllerMetadata(target);
    metadata.tags = tags.map(normalizeTag);
  };
}

export function ApiSchemas(schemas: Record<string, OpenApiSchema>): ClassDecorator {
  return (target) => {
    const metadata = getOrCreateControllerMetadata(target);
    metadata.schemas = {
      ...metadata.schemas,
      ...schemas,
    };
  };
}

export function ApiOperation(options: ApiOperationOptions): MethodDecorator {
  return (target, propertyKey) => {
    const metadata = getOrCreateMethodMetadata(target, propertyKey);
    metadata.operation = options;
  };
}

export function ApiBody(options: ApiBodyOptions): MethodDecorator {
  return (target, propertyKey) => {
    const metadata = getOrCreateMethodMetadata(target, propertyKey);
    metadata.body = {
      required: true,
      ...options,
    };
  };
}

export function ApiResponse(options: ApiResponseOptions): MethodDecorator {
  return (target, propertyKey) => {
    const metadata = getOrCreateMethodMetadata(target, propertyKey);
    metadata.responses = metadata.responses.filter((item) => item.status !== options.status);
    metadata.responses.push(options);
  };
}

export function ApiOkResponse(options: Omit<ApiResponseOptions, "status">): MethodDecorator {
  return ApiResponse({
    status: 200,
    ...options,
  });
}

export function ApiBadRequestResponse(
  options: Partial<Omit<ApiResponseOptions, "status">> = {},
): MethodDecorator {
  return ApiResponse({
    status: 400,
    description: "请求参数错误",
    ...options,
  });
}

export function getControllerApiMetadata(ControllerClass: Function): ControllerApiMetadata {
  return (
    controllerApiMetadata.get(ControllerClass) || {
      tags: [],
      schemas: {},
    }
  );
}

export function getMethodApiMetadata(
  controllerPrototype: object,
  propertyKey: PropertyKey,
): MethodApiMetadata {
  return (
    methodApiMetadata.get(controllerPrototype)?.get(propertyKey) || {
      responses: [],
    }
  );
}
