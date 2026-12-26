import * as lark from "@larksuiteoapi/node-sdk";
import baseConfig from "../config/base-config.js";

export class FeishuClientService {
  private client: lark.Client | null = null;

  getClient(): lark.Client {
    const appId = baseConfig.FEISHU_CONFIG?.APP_ID;
    const appSecret = baseConfig.FEISHU_CONFIG?.APP_SECRET;

    if (!appId || !appSecret) {
      throw new Error("Feishu integration is not configured");
    }

    if (!this.client) {
      this.client = new lark.Client({
        appId,
        appSecret,
        appType: lark.AppType.SelfBuild,
        domain: lark.Domain.Feishu,
        loggerLevel: lark.LoggerLevel.error,
      });
    }

    return this.client;
  }
}
