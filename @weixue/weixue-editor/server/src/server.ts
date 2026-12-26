import { createServer, type Server } from "node:http";
import { networkInterfaces } from "node:os";
import type Koa from "koa";
import baseConfig from "./config/base-config.js";

export function startServer(app: Koa): Server {
  const { HOST: host, PORT: port } = baseConfig.SERVER;
  const server = createServer(app.callback());
  server.requestTimeout = baseConfig.SERVER.REQUEST_TIMEOUT_MS;
  server.headersTimeout = Math.min(
    baseConfig.SERVER.HEADERS_TIMEOUT_MS,
    baseConfig.SERVER.REQUEST_TIMEOUT_MS,
  );
  server.keepAliveTimeout = baseConfig.SERVER.KEEP_ALIVE_TIMEOUT_MS;
  server.maxRequestsPerSocket = 1_000;

  server.listen(port, host, () => {
    console.log(JSON.stringify({
      level: "info",
      event: "server_started",
      version: baseConfig.APP_VERSION,
      environment: baseConfig.SERVER.NODE_ENV,
      host,
      port,
      localUrl: `http://localhost:${port}`,
      networkUrls: baseConfig.SERVER.IS_PRODUCTION ? undefined : getNetworkUrls(port),
    }));
  });

  let shuttingDown = false;
  const shutdown = (signal: NodeJS.Signals) => {
    if (shuttingDown) return;
    shuttingDown = true;
    console.log(JSON.stringify({ level: "info", event: "server_stopping", signal }));

    const forceExitTimer = setTimeout(() => {
      console.error(JSON.stringify({ level: "error", event: "forced_shutdown" }));
      process.exit(1);
    }, baseConfig.SERVER.SHUTDOWN_TIMEOUT_MS);
    forceExitTimer.unref();

    server.close((error) => {
      clearTimeout(forceExitTimer);
      if (error) {
        console.error(JSON.stringify({ level: "error", event: "shutdown_error", error: error.message }));
        process.exit(1);
      }
      process.exit(0);
    });
  };

  process.once("SIGTERM", shutdown);
  process.once("SIGINT", shutdown);
  return server;
}

function getNetworkUrls(port: number): string[] {
  const urls: string[] = [];

  for (const entries of Object.values(networkInterfaces())) {
    if (!entries) continue;

    for (const entry of entries) {
      if (entry.family === "IPv4" && !entry.internal) {
        urls.push(`http://${entry.address}:${port}`);
      }
    }
  }

  return urls;
}
