import { Node, mergeAttributes } from "@tiptap/core";
import { VueNodeViewRenderer } from "@tiptap/vue-3";
import FlowChartNode from "../../nodes/FlowChartNode.vue";
import FlowChartStepNode from "../../nodes/FlowChartStepNode.vue";
import { registerTransformer } from "../../utils/transformerRegistry";
import {
  createFlowChartTemplate,
  generateFlowChartKey,
  normalizeFlowChart,
  type FlowChartData,
  type FlowChartTemplate,
} from "../../utils/flowChart";

function decodeChartAttribute(element: HTMLElement): FlowChartData | null {
  const value = element.getAttribute("data-flow-chart");
  if (!value) return null;
  try {
    return normalizeFlowChart(JSON.parse(decodeURIComponent(value)));
  } catch {
    return null;
  }
}

/**
 * 旧版流程图步骤节点继续留在 schema 中，保证历史 Tiptap JSON 能被读取。
 * v2 新数据不再创建此节点，而是作为一个自由画布原子块保存。
 */
export const FlowChartStep = Node.create({
  name: "flowChartStep",
  content: "inline*",
  defining: true,

  addAttributes() {
    return { _key: { default: null } };
  },

  parseHTML() {
    return [{ tag: 'div[data-type="flowChartStep"]' }];
  },

  renderHTML({ HTMLAttributes }) {
    return ["div", mergeAttributes(HTMLAttributes, { "data-type": "flowChartStep" }), 0];
  },

  addNodeView() {
    return VueNodeViewRenderer(FlowChartStepNode);
  },
});

export interface FlowChartExtensionOptions {
  getNormalBlankStartIndex?: () => number;
  getNormalBlankSequenceRevision?: () => number;
}

export const FlowChart = Node.create<FlowChartExtensionOptions>({
  name: "flowChart",
  group: "block",
  atom: true,
  selectable: true,
  draggable: true,
  isolating: true,
  defining: true,

  addOptions() {
    return {
      getNormalBlankStartIndex: undefined,
      getNormalBlankSequenceRevision: undefined,
    };
  },

  addAttributes() {
    return {
      _key: { default: null },
      chart: {
        default: null,
        parseHTML: (element: HTMLElement) => decodeChartAttribute(element),
        renderHTML: () => ({}),
      },
    };
  },

  parseHTML() {
    return [{ tag: 'div[data-type="flowChart"]' }];
  },

  renderHTML({ node, HTMLAttributes }) {
    const chart = normalizeFlowChart({
      ...(node.attrs.chart || {}),
      _key: node.attrs._key || node.attrs.chart?._key,
    });
    const { chart: _chart, ...safeAttributes } = HTMLAttributes;
    return [
      "div",
      mergeAttributes(safeAttributes, {
        "data-type": "flowChart",
        "data-flow-chart": encodeURIComponent(JSON.stringify(chart)),
      }),
    ];
  },

  addNodeView() {
    return VueNodeViewRenderer(FlowChartNode);
  },

  addCommands() {
    return {
      insertFlowChart:
        (input?: FlowChartData | FlowChartTemplate | string[]) =>
        ({ chain }: any) => {
          let chart: FlowChartData;
          if (Array.isArray(input)) {
            chart = normalizeFlowChart({
              _type: "flowChart",
              _key: generateFlowChartKey("flow-chart"),
              steps: input.map((text) => ({
                _type: "flowChartStep",
                _key: generateFlowChartKey("step"),
                children: text
                  ? [{ _type: "span", _key: generateFlowChartKey("span"), text, marks: [] }]
                  : [],
                markDefs: [],
              })),
            });
          } else if (typeof input === "string") {
            chart = createFlowChartTemplate(input as FlowChartTemplate);
          } else {
            chart = normalizeFlowChart(input || createFlowChartTemplate("linear"));
          }
          return chain().insertContent({
            type: this.name,
            attrs: { _key: chart._key, chart },
          }).run();
        },

      updateFlowChartAt:
        (position: number, input: FlowChartData) =>
        ({ state, dispatch }: any) => {
          const node = state.doc.nodeAt(position);
          if (!node || node.type.name !== this.name) return false;
          const chart = normalizeFlowChart({
            ...input,
            _key: node.attrs._key || input?._key,
          });
          if (dispatch) {
            dispatch(state.tr.setNodeMarkup(position, undefined, {
              ...node.attrs,
              _key: chart._key,
              chart,
            }));
          }
          return true;
        },
    } as any;
  },
});

registerTransformer("flowChart", {
  toTiptap: (block: any) => {
    const chart = normalizeFlowChart(block);
    return {
      type: "flowChart",
      attrs: { _key: chart._key, chart },
    };
  },
  toPortableText: (node: any, context: any) => {
    if (node.attrs?.chart) {
      return normalizeFlowChart({
        ...node.attrs.chart,
        _key: node.attrs?._key || node.attrs.chart?._key,
      });
    }

    return normalizeFlowChart({
      _type: "flowChart",
      _key: node.attrs?._key,
      steps: (node.content || []).map((step: any) => {
        const block = context.convert({
          type: "paragraph",
          attrs: { _key: step.attrs?._key },
          content: step.content || [],
        }, "block") as any;
        return {
          _type: "flowChartStep",
          _key: step.attrs?._key || generateFlowChartKey("step"),
          children: block?.children || [],
          markDefs: block?.markDefs || [],
        };
      }),
    });
  },
});

export type {
  FlowChartAnchor,
  FlowChartAnswerBankItem,
  FlowChartArrow,
  FlowChartBlank,
  FlowChartData,
  FlowChartEdgeData,
  FlowChartEdgeLabel,
  FlowChartNodeData,
  FlowChartWordBlank,
  FlowChartWordBlankOption,
  FlowChartPoint,
  FlowChartRoute,
  FlowChartShape,
  FlowChartTemplate,
} from "../../utils/flowChart";
