import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import QuestionSequenceNode from "../../nodes/QuestionSequenceNode.vue";
import { registerTransformer } from "../../utils/transformerRegistry";
import {
  canInsertQuestionSequenceVariant,
  createQuestionSequenceCounts,
  DEFAULT_QUESTION_SEQUENCE_LIMITS,
  normalizeQuestionSequenceVariant,
  type QuestionSequenceCounts,
  type QuestionSequenceLimit,
  type QuestionSequenceVariant,
} from "../../utils/questionSequence";

export interface QuestionSequenceExtensionOptions {
  questionSequenceLimit?: QuestionSequenceLimit;
  getQuestionSequenceCount?: () => number;
  getQuestionSequenceCounts?: () => QuestionSequenceCounts;
}

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    questionSequence: {
      insertQuestionSequence: (variant: QuestionSequenceVariant) => ReturnType;
    };
  }
}

export const QuestionSequence = Node.create<QuestionSequenceExtensionOptions>({
  name: "questionSequence",
  inline: true,
  group: "inline",
  atom: true,
  selectable: true,
  draggable: false,

  addOptions() {
    return {
      questionSequenceLimit: { ...DEFAULT_QUESTION_SEQUENCE_LIMITS },
    };
  },

  addAttributes() {
    return {
      _key: { default: null },
      variant: {
        default: "single",
        parseHTML: (element: HTMLElement) =>
          normalizeQuestionSequenceVariant(element.getAttribute("data-variant")),
        renderHTML: (attributes: Record<string, unknown>) => ({
          "data-variant": normalizeQuestionSequenceVariant(attributes.variant),
        }),
      },
    };
  },

  parseHTML() {
    return [{ tag: 'span[data-type="questionSequence"]' }];
  },

  renderHTML({ HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-type": "questionSequence",
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(QuestionSequenceNode);
  },

  addCommands() {
    return {
      insertQuestionSequence:
        (variant: QuestionSequenceVariant) =>
        ({ chain }: any) => {
          const normalizedVariant = normalizeQuestionSequenceVariant(variant);
          const counts = this.options.getQuestionSequenceCounts?.()
            || createQuestionSequenceCounts();
          if (!this.options.getQuestionSequenceCounts) {
            this.editor.state.doc.descendants((node: any) => {
              if (node.type.name !== this.name) return;
              counts[normalizeQuestionSequenceVariant(node.attrs?.variant)] += 1;
            });
          }
          if (!canInsertQuestionSequenceVariant(
            normalizedVariant,
            this.options.questionSequenceLimit,
            counts,
            this.options.getQuestionSequenceCount?.(),
          )) {
            return false;
          }

          return chain()
            .insertContent({
              type: this.name,
              attrs: {
                variant: normalizedVariant,
              },
            })
            .run();
        },
    };
  },
});

registerTransformer("questionSequence", {
  toTiptap: (child) => ({
    type: "questionSequence",
    attrs: {
      _key: child._key || null,
      variant: normalizeQuestionSequenceVariant(child.variant),
    },
  }),
  toPortableText: (node) => ({
    _type: "questionSequence",
    variant: normalizeQuestionSequenceVariant(node.attrs?.variant),
  }),
});
