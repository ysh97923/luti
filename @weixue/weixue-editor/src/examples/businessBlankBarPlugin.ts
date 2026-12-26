import { Node, mergeAttributes, type Editor } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import { h } from "vue";
import BusinessBlankBarNode from "./BusinessBlankBarNode.vue";
import {
  PLUGIN_API_VERSION,
  defineWeixueEditorPlugin,
} from "../WeixueEditor/plugin";

export type BusinessBlankBarAppearance = "underline" | "box";
export type BusinessBlankBarWidth = "small" | "medium" | "large";

export interface BusinessBlankBarInput {
  id?: string;
  appearance?: BusinessBlankBarAppearance;
  width?: BusinessBlankBarWidth;
}

export interface BusinessBlankBarPluginOptions {
  defaultAppearance?: BusinessBlankBarAppearance;
  defaultWidth?: BusinessBlankBarWidth;
}

export interface BusinessBlankBarApi {
  createContent(input?: BusinessBlankBarInput): Record<string, any>;
  insert(editor: Editor, input?: BusinessBlankBarInput): boolean;
}

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    businessBlankBar: {
      insertBusinessBlankBar(input?: BusinessBlankBarInput): ReturnType;
    };
  }
}

function createKey() {
  return Math.random().toString(36).slice(2, 10);
}

function createId() {
  return `business-blank-${Math.random().toString(36).slice(2, 8)}`;
}

function visitValues(value: any, visitor: (entry: any) => void) {
  if (Array.isArray(value)) {
    value.forEach((entry) => visitValues(entry, visitor));
    return;
  }
  if (!value || typeof value !== "object") return;
  visitor(value);
  Object.values(value).forEach((entry) => visitValues(entry, visitor));
}

export const businessBlankBarPlugin = defineWeixueEditorPlugin<
  BusinessBlankBarPluginOptions,
  BusinessBlankBarApi
>({
  id: "example.business-blank-bar",
  version: "1.0.0",
  apiVersion: PLUGIN_API_VERSION,
  create(context, options) {
    const normalize = (input: BusinessBlankBarInput = {}) => ({
      _key: createKey(),
      _version: 1,
      id: input.id || createId(),
      appearance: input.appearance || options?.defaultAppearance || "underline",
      width: input.width || options?.defaultWidth || "medium",
    });

    const BusinessBlankBar = Node.create({
      name: "businessBlankBar",
      group: "inline",
      inline: true,
      atom: true,
      selectable: true,
      addOptions() {
        return {
          onClick: (payload: unknown) => context.emit("blank-bar-click", payload),
        };
      },
      addAttributes() {
        return {
          _key: { default: null },
          _version: { default: 1 },
          id: { default: null },
          appearance: { default: "underline" },
          width: { default: "medium" },
        };
      },
      parseHTML() {
        return [{ tag: 'span[data-type="business-blank-bar"]' }];
      },
      renderHTML({ HTMLAttributes }) {
        const { appearance, width, ...attributes } = HTMLAttributes;
        return ["span", mergeAttributes(attributes, {
          "data-type": "business-blank-bar",
          "data-appearance": appearance,
          "data-width": width,
          class: `business-blank-bar is-${appearance} is-${width}`,
        })];
      },
      addNodeView() {
        return VueNodeViewRenderer(BusinessBlankBarNode);
      },
      addCommands() {
        return {
          insertBusinessBlankBar: (input = {}) => ({ chain }) => {
            const attrs = normalize(input);
            return chain().insertContent({ type: this.name, attrs }).run();
          },
        };
      },
    });

    const api: BusinessBlankBarApi = {
      createContent(input = {}) {
        const attrs = normalize(input);
        return { type: "businessBlankBar", attrs };
      },
      insert(editor, input = {}) {
        return editor.commands.insertBusinessBlankBar(input);
      },
    };

    return {
      extensions: [BusinessBlankBar],
      keyedTypes: ["businessBlankBar"],
      transformers: [{
        portableType: "businessBlankBar",
        tiptapType: "businessBlankBar",
        kind: "node",
        keyed: true,
        toTiptap: (value) => ({
          type: "businessBlankBar",
          attrs: {
            _key: value._key,
            _version: value._version || 1,
            id: value.id,
            appearance: value.appearance || "underline",
            width: value.width || "medium",
          },
        }),
        toPortableText: (node) => ({
          _type: "businessBlankBar",
          _key: node.attrs?._key,
          _version: node.attrs?._version || 1,
          id: node.attrs?.id,
          appearance: node.attrs?.appearance || "underline",
          width: node.attrs?.width || "medium",
        }),
      }],
      renderers: {
        vue: {
          types: {
            businessBlankBar: (value) => h("span", {
              class: ["business-blank-bar", `is-${value.appearance}`, `is-${value.width}`],
              "data-id": value.id,
            }, "____"),
          },
        },
        html: {
          types: {
            businessBlankBar: (value, renderContext) =>
              `<span class="business-blank-bar is-${renderContext.escapeAttr(value.appearance)} is-${renderContext.escapeAttr(value.width)}" data-id="${renderContext.escapeAttr(value.id)}">____</span>`,
          },
        },
        origin: {
          businessBlankBar: (value) => `[blank:${value.id || ""}]`,
        },
      },
      markers: [(value) => {
        const markers: any[] = [];
        visitValues(value, (entry) => {
          const portable = entry._type === "businessBlankBar";
          const tiptap = entry.type === "businessBlankBar";
          if (portable || tiptap) {
            const data = portable ? entry : entry.attrs || {};
            markers.push({
              id: data.id,
              type: "businessBlankBar",
              appearance: data.appearance,
              width: data.width,
            });
          }
        });
        return markers;
      }],
      markdown: [{
        name: "business-blank-bar",
        test: (text) => /\[\[blank:[^\]]+\]\]/.test(text),
        parse: (text) => {
          const match = /\[\[blank:([^\]]+)\]\]/.exec(text);
          if (!match) return null;
          return [{
            _type: "block",
            _key: createKey(),
            style: "normal",
            children: [{
              _type: "businessBlankBar",
              ...normalize({ id: match[1] }),
              marks: [],
            }],
            markDefs: [],
          }];
        },
      }],
      clipboard: [{
        name: "regenerate-business-blank-id",
        parse: (value) => {
          const clone = JSON.parse(JSON.stringify(value));
          visitValues(clone, (entry) => {
            if (entry._type === "businessBlankBar") {
              entry._key = createKey();
              entry.id = createId();
            }
          });
          return clone;
        },
      }],
      migrations: [{
        portableType: "businessBlankBar",
        fromVersion: 0,
        toVersion: 1,
        migrate: (value: any) => ({
          ...value,
          appearance: value.appearance || "underline",
          width: value.width || "medium",
        }),
      }],
      api,
    };
  },
});
