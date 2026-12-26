import type { AnyExtension } from "@tiptap/core";
import { defineWeixueEditorPlugin } from "./sdk";
import { PLUGIN_API_VERSION, type PortableTextTransformer } from "./types";
import { freezeRegisteredTransformers } from "../utils/transformerRegistry";

export const CORE_PLUGIN_ID = "weixue.core";

export function createCorePlugin(extensions: AnyExtension[] = []) {
  return defineWeixueEditorPlugin({
    id: CORE_PLUGIN_ID,
    version: "1.0.0",
    apiVersion: PLUGIN_API_VERSION,
    create: () => ({
      extensions,
      transformers: Object.entries(freezeRegisteredTransformers()).map(([type, transformer]) => ({
        portableType: type,
        tiptapType: type,
        kind: "node",
        pluginId: CORE_PLUGIN_ID,
        toTiptap: (value, context) => transformer.toTiptap(value, context as any),
        toPortableText: (node, context) => transformer.toPortableText(node, context as any),
      } satisfies PortableTextTransformer)),
    }),
  });
}
