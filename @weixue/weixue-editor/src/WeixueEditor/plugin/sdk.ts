import { PLUGIN_API_VERSION } from "./types";
import type {
  ConfiguredWeixueEditorPlugin,
  PluginValidationResult,
  WeixueEditorPlugin,
  WeixueEditorPluginInput,
} from "./types";

export function defineWeixueEditorPlugin<TOptions = undefined, TApi = unknown>(
  plugin: WeixueEditorPlugin<TOptions, TApi>,
): WeixueEditorPlugin<TOptions, TApi> {
  return Object.freeze({ ...plugin });
}

export function configureWeixueEditorPlugin<TOptions, TApi>(
  plugin: WeixueEditorPlugin<TOptions, TApi>,
  options: TOptions,
  configSignature?: string,
): ConfiguredWeixueEditorPlugin<TOptions, TApi> {
  return Object.freeze({ plugin, options, configSignature });
}

export function isConfiguredWeixueEditorPlugin(
  value: WeixueEditorPluginInput,
): value is ConfiguredWeixueEditorPlugin<any, any> {
  return !!value && typeof value === "object" && "plugin" in value && "options" in value;
}

export function normalizePluginInput(input: WeixueEditorPluginInput): ConfiguredWeixueEditorPlugin<any, any> {
  return isConfiguredWeixueEditorPlugin(input)
    ? input
    : { plugin: input, options: undefined };
}

export function getPluginsSignature(plugins: readonly WeixueEditorPluginInput[] = []): string {
  return plugins.map((input) => {
    const configured = normalizePluginInput(input);
    return configured.configSignature || `${configured.plugin.id}@${configured.plugin.version}`;
  }).join("|");
}

export async function validateWeixueEditorPlugins(
  plugins: readonly WeixueEditorPluginInput[] = [],
): Promise<PluginValidationResult> {
  const { createPluginHost } = await import("./PluginHost");
  const diagnostics: PluginValidationResult["diagnostics"] = [];

  try {
    const host = await createPluginHost(plugins, {
      dryRun: true,
      onError: (error) => diagnostics.push({
        level: error.fatal ? "error" : "warning",
        pluginId: error.pluginId,
        code: error.code,
        message: error.message,
      }),
    });
    const summary = host.getSummary();
    await host.destroy();
    return {
      valid: !diagnostics.some((entry) => entry.level === "error"),
      orderedPluginIds: summary.pluginIds,
      diagnostics,
      extensions: summary.extensions,
      portableTypes: summary.portableTypes,
    };
  } catch (cause: any) {
    const error = cause?.pluginError;
    diagnostics.push({
      level: "error",
      pluginId: error?.pluginId || "@weixue/plugin-host",
      code: error?.code || "PLUGIN_VALIDATION_FAILED",
      message: error?.message || String(cause?.message || cause),
    });
    return {
      valid: false,
      orderedPluginIds: [],
      diagnostics,
      extensions: [],
      portableTypes: [],
    };
  }
}

export { PLUGIN_API_VERSION };

