import { createApp } from "./app.js";
import { assertStartupConfig } from "./config/validate-config.js";
import { registerApiDocs } from "./registerApiDocs.js";
import { startServer } from "./server.js";

assertStartupConfig();
startServer(createApp({ beforeRoutes: registerApiDocs }));
