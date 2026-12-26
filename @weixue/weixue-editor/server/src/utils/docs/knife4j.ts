import { createRequire } from "node:module";

const require = createRequire(import.meta.url);

interface Knife4jDocInstance {
  serveKoa(prefix?: string): (ctx: unknown, next: () => Promise<void>) => Promise<void>;
  serveKoaRootServices(prefix?: string): (ctx: unknown, next: () => Promise<void>) => Promise<void>;
  getKnife4jUiPath(): string;
}

type Knife4jDocConstructor = new (swaggerJson: object, name?: string) => Knife4jDocInstance;

interface Knife4jDocModule {
  default?: Knife4jDocConstructor;
  Knife4jDoc?: Knife4jDocConstructor;
}

export function createKnife4jDoc(swaggerJson: object, name: string): Knife4jDocInstance {
  const knife4jModule = require("node-knife4j-ui") as Knife4jDocModule | Knife4jDocConstructor;
  const Knife4jDoc =
    typeof knife4jModule === "function"
      ? knife4jModule
      : knife4jModule.default || knife4jModule.Knife4jDoc;

  if (!Knife4jDoc) {
    throw new Error("node-knife4j-ui did not export Knife4jDoc.");
  }

  return new Knife4jDoc(swaggerJson, name);
}
