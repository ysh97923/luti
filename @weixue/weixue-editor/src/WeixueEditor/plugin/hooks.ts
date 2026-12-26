import type { PluginHost } from "./PluginHost";
import type {
  PluginClipboardContext,
  PluginMarkdownContext,
} from "./types";

function reportHookError(
  host: PluginHost,
  pluginId: string,
  code: string,
  message: string,
  cause: unknown,
) {
  host.report({
    pluginId,
    phase: "runtime",
    code,
    fatal: false,
    message,
    cause,
  });
}

export function runPluginMarkdownHandlersSync(
  host: PluginHost,
  text: string,
  source: PluginMarkdownContext["source"],
): unknown | null {
  const context: PluginMarkdownContext = {
    source,
    getPluginApi: <T>(id: string) => host.getPluginApi<T>(id),
  };

  for (const { pluginId, handler } of host.markdownHandlers) {
    try {
      if (!handler.test(text, context)) continue;
      const result = handler.parse(text, context);
      if (result && typeof (result as any).then === "function") {
        reportHookError(host, pluginId, "ASYNC_MARKDOWN_IN_SYNC_API", `插件 ${pluginId} 的 ${handler.name} 返回 Promise，当前同步解析入口已跳过`, undefined);
        continue;
      }
      if (result != null) return result;
    } catch (cause) {
      reportHookError(host, pluginId, "PLUGIN_MARKDOWN_HANDLER_FAILED", `插件 ${pluginId} 的 Markdown handler ${handler.name} 执行失败`, cause);
    }
  }
  return null;
}

export async function runPluginMarkdownHandlers(
  host: PluginHost,
  text: string,
  source: PluginMarkdownContext["source"],
): Promise<unknown | null> {
  const context: PluginMarkdownContext = {
    source,
    getPluginApi: <T>(id: string) => host.getPluginApi<T>(id),
  };

  for (const { pluginId, handler } of host.markdownHandlers) {
    try {
      if (!handler.test(text, context)) continue;
      const result = await handler.parse(text, context);
      if (result != null) return result;
    } catch (cause) {
      reportHookError(host, pluginId, "PLUGIN_MARKDOWN_HANDLER_FAILED", `插件 ${pluginId} 的 Markdown handler ${handler.name} 执行失败`, cause);
    }
  }
  return null;
}

export function runPluginClipboardHandlers(
  host: PluginHost,
  value: unknown,
  direction: PluginClipboardContext["direction"],
): unknown {
  const context: PluginClipboardContext = {
    direction,
    getPluginApi: <T>(id: string) => host.getPluginApi<T>(id),
  };
  let current = value;

  host.clipboardHandlers.forEach(({ pluginId, handler }) => {
    const hook = direction === "serialize" ? handler.serialize : handler.parse;
    if (!hook) return;
    try {
      const next = hook(current, context);
      if (next !== undefined) current = next;
    } catch (cause) {
      reportHookError(host, pluginId, "PLUGIN_CLIPBOARD_HANDLER_FAILED", `插件 ${pluginId} 的 clipboard handler ${handler.name} 执行失败`, cause);
    }
  });

  return current;
}

/** 引用修复失败时拒绝本次插入，不退回含源引用的内容。 */
export function repairPluginPastedReferences(
  host: PluginHost | undefined,
  content: import('@tiptap/core').JSONContent[],
  mappings: readonly import('./types').PastedIdentityMapping[],
  editor: import('@tiptap/core').Editor,
): import('@tiptap/core').JSONContent[] | null {
  let result = content;
  for (const {pluginId,handler} of host?.pasteReferenceHandlers || []) {
    try {
      const next = handler.repair(result,{mappings,editor,getPluginApi: id => host!.getPluginApi(id)});
      if (next === null) {
        reportHookError(host!,pluginId,'PASTE_REFERENCE_REJECTED','粘贴内容的引用无法在目标位置恢复',undefined);
        return null;
      }
      if (!Array.isArray(next)) throw new TypeError('引用修复必须返回内容数组或 null');
      result = next;
    } catch (cause) {
      reportHookError(host!,pluginId,'PASTE_REFERENCE_FAILED','粘贴引用修复失败，未插入内容',cause);
      return null;
    }
  }
  return result;
}
