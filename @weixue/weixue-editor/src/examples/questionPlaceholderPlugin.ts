import { Node, mergeAttributes, type Editor } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import { h } from "vue";
import QuestionPlaceholderNode from "./QuestionPlaceholderNode.vue";
import {
  PLUGIN_API_VERSION,
  defineWeixueEditorPlugin,
} from "../WeixueEditor/plugin";

export type QuestionPlaceholderAppearance = "underline" | "box";
export type QuestionPlaceholderWidth = "small" | "medium" | "large";

export interface QuestionPlaceholderInput {
  id?: string;
  label?: string;
  appearance?: QuestionPlaceholderAppearance;
  width?: QuestionPlaceholderWidth;
}

export interface QuestionPlaceholderPluginOptions {
  defaultLabel?: string;
  defaultAppearance?: QuestionPlaceholderAppearance;
  defaultWidth?: QuestionPlaceholderWidth;
}

export interface QuestionPlaceholderApi {
  createContent(input?: QuestionPlaceholderInput): Record<string, any>;
  insert(editor: Editor, input?: QuestionPlaceholderInput): boolean;
}

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    questionPlaceholder: {
      insertQuestionPlaceholder(input?: QuestionPlaceholderInput): ReturnType;
    };
  }
}

function createKey() {
  return Math.random().toString(36).slice(2, 10);
}

function createId() {
  return `question-placeholder-${Math.random().toString(36).slice(2, 8)}`;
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

export const questionPlaceholderPlugin = defineWeixueEditorPlugin<
  QuestionPlaceholderPluginOptions,
  QuestionPlaceholderApi
>({
  id: "business.question-placeholder",
  version: "1.0.0",
  apiVersion: PLUGIN_API_VERSION,
  create(context, options) {
    const normalize = (input: QuestionPlaceholderInput = {}) => ({
      _key: createKey(),
      _version: 1,
      id: input.id || createId(),
      label: input.label ?? options?.defaultLabel ?? "",
      appearance: input.appearance || options?.defaultAppearance || "underline",
      width: input.width || options?.defaultWidth || "medium",
    });

    const QuestionPlaceholder = Node.create({
      name: "questionPlaceholder",
      group: "inline",
      inline: true,
      atom: true,
      selectable: true,
      addOptions() {
        return {
          onClick: (payload: unknown) => context.emit("placeholder-click", payload),
        };
      },
      addAttributes() {
        return {
          _key: { default: null },
          _version: { default: 1 },
          id: { default: null },
          label: { default: "" },
          appearance: { default: "underline" },
          width: { default: "medium" },
        };
      },
      parseHTML() {
        return [{ tag: 'span[data-type="question-placeholder"]' }];
      },
      renderHTML({ HTMLAttributes }) {
        const { appearance, width, label, ...attributes } = HTMLAttributes;
        return ["span", mergeAttributes(attributes, {
          "data-type": "question-placeholder",
          "data-appearance": appearance,
          "data-width": width,
          "data-label": label,
          class: `question-placeholder is-${appearance} is-${width}`,
        }), label ?? ""];
      },
      addNodeView() {
        return VueNodeViewRenderer(QuestionPlaceholderNode);
      },
      addCommands() {
        return {
          insertQuestionPlaceholder: (input = {}) => ({ chain }) => {
            const attrs = normalize(input);
            return chain().insertContent({ type: this.name, attrs }).run();
          },
        };
      },
    });

    const api: QuestionPlaceholderApi = {
      createContent(input = {}) {
        return { type: "questionPlaceholder", attrs: normalize(input) };
      },
      insert(editor, input = {}) {
        return editor.commands.insertQuestionPlaceholder(input);
      },
    };

    return {
      extensions: [QuestionPlaceholder],
      keyedTypes: ["questionPlaceholder"],
      transformers: [{
        portableType: "questionPlaceholder",
        tiptapType: "questionPlaceholder",
        kind: "node",
        keyed: true,
        toTiptap: (value) => ({
          type: "questionPlaceholder",
          attrs: {
            _key: value._key,
            _version: value._version || 1,
            id: value.id,
            label: value.label ?? options?.defaultLabel ?? "",
            appearance: value.appearance || options?.defaultAppearance || "underline",
            width: value.width || options?.defaultWidth || "medium",
          },
        }),
        toPortableText: (node) => ({
          _type: "questionPlaceholder",
          _key: node.attrs?._key,
          _version: node.attrs?._version || 1,
          id: node.attrs?.id,
          label: node.attrs?.label ?? "",
          appearance: node.attrs?.appearance || "underline",
          width: node.attrs?.width || "medium",
        }),
      }],
      renderers: {
        vue: {
          types: {
            questionPlaceholder: (value) => h("span", {
              class: [
                "question-placeholder",
                `is-${value.appearance || "underline"}`,
                `is-${value.width || "medium"}`,
              ],
              "data-id": value.id,
            }, value.label ?? ""),
          },
        },
        html: {
          types: {
            questionPlaceholder: (value, renderContext) => {
              const appearance = renderContext.escapeAttr(value.appearance || "underline");
              const width = renderContext.escapeAttr(value.width || "medium");
              const label = renderContext.escapeHtml(value.label ?? "");
              return `<span class="question-placeholder is-${appearance} is-${width}" data-id="${renderContext.escapeAttr(value.id)}">${label}</span>`;
            },
          },
        },
        origin: {
          questionPlaceholder: (value) => `[placeholder:${value.id || ""}]`,
        },
      },
      markers: [(value) => {
        const markers: any[] = [];
        visitValues(value, (entry) => {
          if (entry._type !== "questionPlaceholder" && entry.type !== "questionPlaceholder") return;
          const data = entry._type ? entry : entry.attrs || {};
          markers.push({
            id: data.id,
            type: "questionPlaceholder",
            label: data.label,
            appearance: data.appearance,
            width: data.width,
          });
        });
        return markers;
      }],
      clipboard: [{
        name: "regenerate-question-placeholder-id",
        parse: (value) => {
          const clone = JSON.parse(JSON.stringify(value));
          visitValues(clone, (entry) => {
            if (entry._type === "questionPlaceholder") {
              entry._key = createKey();
              entry.id = createId();
            }
          });
          return clone;
        },
      }],
      api,
    };
  },
});
