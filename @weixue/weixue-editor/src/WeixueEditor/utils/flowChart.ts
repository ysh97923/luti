export type FlowChartShape =
  | "none"
  | "rectangle"
  | "roundedRectangle"
  | "diamond"
  | "ellipse"
  | "terminator"
  | "junction";

export type FlowChartRoute = "straight" | "orthogonal" | "bezier";
export type FlowChartArrow = "none" | "end" | "both";
export type FlowChartAnchor = "top" | "right" | "bottom" | "left" | "auto";
export type FlowChartTemplate = "linear" | "rail" | "branch" | "cycle" | "textBranch" | "blank";

export interface FlowChartPoint {
  x: number;
  y: number;
}

export interface FlowChartBounds extends FlowChartPoint {
  width: number;
  height: number;
}

export interface FlowChartBlank {
  _type: "normalBlank";
  _key: string;
  id: string;
  presentation?: "dotted" | "underline" | "box";
  minWidth?: number;
  placeholder?: string;
  answer?: string;
  acceptedAnswers?: string[];
  allowDrag?: boolean;
  allowInput?: boolean;
}

export interface FlowChartWordBlankOption {
  _key: string;
  value: string;
  isAnswer: boolean;
}

export interface FlowChartWordBlank {
  _type: "wordBlank";
  _key: string;
  id: string;
  original: string;
  options?: FlowChartWordBlankOption[];
}

export interface FlowChartSpan {
  _type: "span";
  _key: string;
  text: string;
  marks: string[];
}

export type FlowChartInline = FlowChartSpan | FlowChartBlank | FlowChartWordBlank | Record<string, any>;

export interface FlowChartNodeData {
  _type: "flowChartNode";
  _key: string;
  shape: FlowChartShape;
  bounds: FlowChartBounds;
  children: FlowChartInline[];
  markDefs: any[];
  styles?: {
    borderColor?: string;
    borderWidth?: number;
    backgroundColor?: string;
    color?: string;
    textAlign?: "left" | "center" | "right";
    fontSize?: number;
    fontWeight?: number;
  };
}

export interface FlowChartEdgeLabel {
  position?: number;
  offsetX?: number;
  offsetY?: number;
  children: FlowChartInline[];
  markDefs: any[];
}

export interface FlowChartEdgeData {
  _type: "flowChartEdge";
  _key: string;
  source: { nodeKey: string; anchor: FlowChartAnchor };
  target: { nodeKey: string; anchor: FlowChartAnchor };
  route: FlowChartRoute;
  arrow: FlowChartArrow;
  waypoints?: FlowChartPoint[];
  label?: FlowChartEdgeLabel;
  styles?: {
    color?: string;
    width?: number;
    dashed?: boolean;
  };
}

export interface FlowChartAnswerBankItem {
  _key: string;
  label: string;
  value: string;
  maxUses?: number | null;
}

export interface FlowChartData {
  _type: "flowChart";
  _key: string;
  version: 2;
  canvas: { width: number; height: number };
  nodes: FlowChartNodeData[];
  edges: FlowChartEdgeData[];
  answerBank: FlowChartAnswerBankItem[];
}

const DEFAULT_CANVAS = { width: 960, height: 640 };
const DEFAULT_NODE_SIZE = { width: 180, height: 64 };

export function generateFlowChartKey(prefix = "flow"): string {
  return `${prefix}-${Math.random().toString(36).slice(2, 10)}`;
}

function finiteNumber(value: unknown, fallback: number, minimum = 0): number {
  const number = Number(value);
  return Number.isFinite(number) ? Math.max(minimum, number) : fallback;
}

function normalizeChildren(children: any): FlowChartInline[] {
  if (!Array.isArray(children)) return [];
  return children
    .filter((child) => child && typeof child === "object")
    .map((child) => {
      if (child._type === "normalBlank") {
        const id = String(child.id || generateFlowChartKey("fb"));
        const source: any = { ...child };
        delete source.questionNo;
        delete source.explanation;
        return {
          ...source,
          _type: "normalBlank",
          _key: child._key || generateFlowChartKey("blank"),
          id,
          presentation: ["dotted", "underline", "box"].includes(child.presentation)
            ? child.presentation
            : "dotted",
          minWidth: finiteNumber(child.minWidth, 96, 32),
          allowDrag: child.allowDrag !== false,
          allowInput: child.allowInput !== false,
          acceptedAnswers: Array.isArray(child.acceptedAnswers)
            ? child.acceptedAnswers.map((answer: unknown) => String(answer)).filter(Boolean)
            : [],
        } as FlowChartBlank;
      }

      if (child._type === "span") {
        return {
          ...child,
          _type: "span",
          _key: child._key || generateFlowChartKey("span"),
          text: String(child.text || ""),
          marks: Array.isArray(child.marks) ? child.marks : [],
        } as FlowChartSpan;
      }

      if (child._type === "wordBlank") {
        const sourceOptions = (Array.isArray(child.options) && child.options.length
          ? child.options
          : [{ value: child.original || "", isAnswer: true }]
        );
        const answerIndex = Math.max(0, sourceOptions.findIndex((option: any) => option?.isAnswer === true));
        const options = sourceOptions.map((option: any, index: number) => ({
          _key: option?._key || generateFlowChartKey("word-option"),
          value: String(option?.value ?? ""),
          isAnswer: index === answerIndex,
        }));
        return {
          ...child,
          _type: "wordBlank",
          _key: child._key || generateFlowChartKey("word-blank"),
          id: String(child.id || generateFlowChartKey("wb")),
          original: String(child.original || ""),
          options,
        } as FlowChartWordBlank;
      }

      return { ...child, _key: child._key || generateFlowChartKey("inline") };
    });
}

function createTextChildren(text = ""): FlowChartInline[] {
  return text
    ? [{ _type: "span", _key: generateFlowChartKey("span"), text, marks: [] }]
    : [];
}

export function createFlowChartNode(
  shape: FlowChartShape = "roundedRectangle",
  x = 390,
  y = 60,
  text = "新节点",
  overrides: Partial<FlowChartNodeData> = {},
): FlowChartNodeData {
  const width = shape === "diamond" ? 150 : shape === "junction" ? 12 : DEFAULT_NODE_SIZE.width;
  const height = shape === "diamond" ? 96 : shape === "junction" ? 12 : DEFAULT_NODE_SIZE.height;
  return {
    ...overrides,
    _type: "flowChartNode",
    _key: overrides._key || generateFlowChartKey("node"),
    shape: overrides.shape || shape,
    styles: {
      borderColor: "#64748b",
      borderWidth: shape === "none" ? 0 : 1.5,
      backgroundColor: shape === "none" || shape === "junction" ? "transparent" : "#ffffff",
      color: "#0f172a",
      textAlign: "center",
      fontSize: 16,
      fontWeight: 400,
      ...(overrides.styles || {}),
    },
    bounds: { x, y, width, height, ...(overrides.bounds || {}) },
    children: overrides.children ? normalizeChildren(overrides.children) : createTextChildren(text),
    markDefs: Array.isArray(overrides.markDefs) ? overrides.markDefs : [],
  };
}

export function createFlowChartEdge(
  sourceNodeKey: string,
  targetNodeKey: string,
  overrides: Partial<FlowChartEdgeData> = {},
): FlowChartEdgeData {
  return {
    ...overrides,
    _type: "flowChartEdge",
    _key: overrides._key || generateFlowChartKey("edge"),
    route: overrides.route || "orthogonal",
    arrow: overrides.arrow || "end",
    styles: { color: "#475569", width: 1.5, dashed: false, ...(overrides.styles || {}) },
    source: {
      nodeKey: sourceNodeKey,
      anchor: "bottom",
      ...(overrides.source || {}),
    },
    target: {
      nodeKey: targetNodeKey,
      anchor: "top",
      ...(overrides.target || {}),
    },
  };
}

function normalizeNode(node: any, index: number): FlowChartNodeData {
  const shape: FlowChartShape = [
    "none",
    "rectangle",
    "roundedRectangle",
    "diamond",
    "ellipse",
    "terminator",
    "junction",
  ].includes(node?.shape)
    ? node.shape
    : "roundedRectangle";
  const fallbackX = 390;
  const fallbackY = 48 + index * 112;
  const source: any = { ...(node || {}) };
  delete source.badge;
  const created = createFlowChartNode(shape, fallbackX, fallbackY, "", source);
  created._key = String(node?._key || generateFlowChartKey("node"));
  created.bounds = {
    x: finiteNumber(node?.bounds?.x, fallbackX),
    y: finiteNumber(node?.bounds?.y, fallbackY),
    width: finiteNumber(node?.bounds?.width, created.bounds.width, 12),
    height: finiteNumber(node?.bounds?.height, created.bounds.height, 12),
  };
  return created;
}

function normalizeEdge(edge: any, nodeKeys: Set<string>): FlowChartEdgeData | null {
  const sourceKey = String(edge?.source?.nodeKey || "");
  const targetKey = String(edge?.target?.nodeKey || "");
  if (!nodeKeys.has(sourceKey) || !nodeKeys.has(targetKey)) return null;
  const route: FlowChartRoute = ["straight", "orthogonal", "bezier"].includes(edge?.route)
    ? edge.route
    : "orthogonal";
  const arrow: FlowChartArrow = ["none", "end", "both"].includes(edge?.arrow)
    ? edge.arrow
    : "end";
  const normalized = createFlowChartEdge(sourceKey, targetKey, {
    ...edge,
    route,
    arrow,
    _key: String(edge?._key || generateFlowChartKey("edge")),
    waypoints: Array.isArray(edge?.waypoints)
      ? edge.waypoints.map((point: any) => ({
          x: finiteNumber(point?.x, 0),
          y: finiteNumber(point?.y, 0),
        }))
      : [],
  });
  if (edge?.label) {
    normalized.label = {
      position: Math.min(1, finiteNumber(edge.label.position, 0.5)),
      offsetX: Number(edge.label.offsetX) || 0,
      offsetY: Number(edge.label.offsetY) || 0,
      children: normalizeChildren(edge.label.children),
      markDefs: Array.isArray(edge.label.markDefs) ? edge.label.markDefs : [],
    };
  }
  return normalized;
}

function legacyStepsToChart(block: any): FlowChartData {
  const steps = Array.isArray(block?.steps) && block.steps.length ? block.steps : [{}];
  const nodes = steps.map((step: any, index: number) => createFlowChartNode(
    "roundedRectangle",
    390,
    48 + index * 112,
    "",
    {
      _key: step?._key || generateFlowChartKey("node"),
      children: step?.children || [],
      markDefs: step?.markDefs || [],
    },
  ));
  return {
    _type: "flowChart",
    _key: block?._key || generateFlowChartKey("flow-chart"),
    version: 2,
    canvas: {
      width: DEFAULT_CANVAS.width,
      height: Math.max(DEFAULT_CANVAS.height, 96 + nodes.length * 112),
    },
    nodes,
    edges: nodes.slice(0, -1).map((node, index) => createFlowChartEdge(node._key, nodes[index + 1]._key)),
    answerBank: [],
  };
}

export function normalizeFlowChart(block: any): FlowChartData {
  if (!block || !Array.isArray(block.nodes)) return legacyStepsToChart(block || {});
  const nodes = block.nodes.map(normalizeNode);
  const nodeKeys = new Set(nodes.map((node) => node._key));
  const edges = (Array.isArray(block.edges) ? block.edges : [])
    .map((edge: any) => normalizeEdge(edge, nodeKeys))
    .filter(Boolean) as FlowChartEdgeData[];
  return {
    _type: "flowChart",
    _key: String(block._key || generateFlowChartKey("flow-chart")),
    version: 2,
    canvas: {
      width: finiteNumber(block.canvas?.width, DEFAULT_CANVAS.width, 480),
      height: finiteNumber(block.canvas?.height, DEFAULT_CANVAS.height, 320),
    },
    nodes,
    edges,
    answerBank: (Array.isArray(block.answerBank) ? block.answerBank : []).map((item: any) => ({
      _key: String(item?._key || generateFlowChartKey("answer")),
      label: String(item?.label || item?.value || ""),
      value: String(item?.value || item?.label || ""),
      maxUses: item?.maxUses === null || Number.isFinite(Number(item?.maxUses))
        ? item.maxUses === null ? null : Math.max(1, Number(item.maxUses))
        : null,
    })),
  };
}

const FLOW_CHART_NODE_VERTICAL_GAP = 20;
const FLOW_CHART_NODE_HORIZONTAL_GAP = 8;

function flowChartCharacterWidth(character: string, fontSize: number): number {
  if (/\s/.test(character)) return fontSize * 0.34;
  if (/[\u2e80-\u9fff\uac00-\ud7af\uff00-\uffef]/.test(character)) return fontSize;
  return fontSize * 0.58;
}

function flowChartInlineWidth(child: any, fontSize: number): number {
  if (child?._type === "normalBlank") return Math.max(32, Number(child.minWidth || 96)) + 6;
  if (child?._type === "wordBlank") {
    const value = String(child.original || child.id || "");
    return Array.from(`[${value}]`).reduce(
      (total, character) => total + flowChartCharacterWidth(character, fontSize),
      0,
    ) + 6;
  }
  return 0;
}

function flowChartNodeContentHeight(node: FlowChartNodeData): number {
  if (node.shape === "junction") return node.bounds.height;
  const fontSize = Math.max(10, Number(node.styles?.fontSize || 16));
  const lineHeight = fontSize * 1.35;
  const paddingX = node.shape === "diamond" ? 52 : 20;
  const paddingY = node.shape === "diamond" ? 32 : 12;
  const borderWidth = Number(node.styles?.borderWidth ?? (node.shape === "none" ? 0 : 1.5));
  const availableWidth = Math.max(24, node.bounds.width - paddingX - borderWidth * 2);
  let lines = 1;
  let lineWidth = 0;
  let lineHeightMax = lineHeight;

  const pushWidth = (width: number, height = lineHeight) => {
    if (lineWidth > 0 && lineWidth + width > availableWidth) {
      lines += 1;
      lineWidth = 0;
    }
    lineWidth += width;
    lineHeightMax = Math.max(lineHeightMax, height);
  };

  (node.children || []).forEach((child: any) => {
    if (child?._type === "normalBlank") {
      pushWidth(flowChartInlineWidth(child, fontSize), Math.max(24, fontSize * 1.25 + 19));
      return;
    }
    if (child?._type === "wordBlank") {
      pushWidth(flowChartInlineWidth(child, fontSize), lineHeight);
      return;
    }
    const text = String(child?.text ?? child?.value ?? "");
    Array.from(text).forEach((character) => {
      if (character === "\r") return;
      if (character === "\n") {
        lines += 1;
        lineWidth = 0;
        return;
      }
      pushWidth(flowChartCharacterWidth(character, fontSize));
    });
  });

  return Math.ceil(lines * lineHeightMax + paddingY + borderWidth * 2);
}

function flowChartNodesOverlapHorizontally(left: FlowChartBounds, right: FlowChartBounds): boolean {
  return left.x < right.x + right.width + FLOW_CHART_NODE_HORIZONTAL_GAP
    && right.x < left.x + left.width + FLOW_CHART_NODE_HORIZONTAL_GAP;
}

/**
 * Derives a display layout without changing the persisted chart. The stored height
 * remains the minimum, while taller content and downstream nodes get enough room.
 */
export function layoutFlowChart(chart: FlowChartData): FlowChartData {
  const nodes = chart.nodes.map((node) => ({
    ...node,
    bounds: { ...node.bounds },
  }));

  nodes.forEach((node) => {
    node.bounds.height = Math.max(node.bounds.height, flowChartNodeContentHeight(node));
  });

  const ordered = [...nodes].sort((left, right) => left.bounds.y - right.bounds.y || left.bounds.x - right.bounds.x);
  const placed: FlowChartNodeData[] = [];
  ordered.forEach((node) => {
    let nextY = node.bounds.y;
    placed.forEach((previous) => {
      if (!flowChartNodesOverlapHorizontally(previous.bounds, node.bounds)) return;
      nextY = Math.max(nextY, previous.bounds.y + previous.bounds.height + FLOW_CHART_NODE_VERTICAL_GAP);
    });
    node.bounds.y = nextY;
    placed.push(node);
  });

  const right = nodes.reduce((max, node) => Math.max(max, node.bounds.x + node.bounds.width), 0);
  const bottom = nodes.reduce((max, node) => Math.max(max, node.bounds.y + node.bounds.height), 0);
  return {
    ...chart,
    nodes,
    canvas: {
      width: Math.max(chart.canvas.width, right + FLOW_CHART_NODE_VERTICAL_GAP),
      height: Math.max(chart.canvas.height, bottom + FLOW_CHART_NODE_VERTICAL_GAP),
    },
  };
}

function addTemplateNode(
  nodes: FlowChartNodeData[],
  shape: FlowChartShape,
  x: number,
  y: number,
  text: string,
  overrides: Partial<FlowChartNodeData> = {},
) {
  const node = createFlowChartNode(shape, x, y, text, overrides);
  nodes.push(node);
  return node;
}

export function createFlowChartTemplate(template: FlowChartTemplate = "linear"): FlowChartData {
  const chart: FlowChartData = {
    _type: "flowChart",
    _key: generateFlowChartKey("flow-chart"),
    version: 2,
    canvas: { ...DEFAULT_CANVAS },
    nodes: [],
    edges: [],
    answerBank: [],
  };

  if (template === "blank") return chart;

  if (template === "linear") {
    const first = addTemplateNode(chart.nodes, "roundedRectangle", 390, 56, "步骤一");
    const second = addTemplateNode(chart.nodes, "roundedRectangle", 390, 184, "步骤二");
    const third = addTemplateNode(chart.nodes, "roundedRectangle", 390, 312, "步骤三");
    chart.edges.push(createFlowChartEdge(first._key, second._key));
    chart.edges.push(createFlowChartEdge(second._key, third._key));
    return chart;
  }

  if (template === "rail") {
    const labels = ["收集资料", "按颜色分类", "清洗碎片", "", "放入熔炉加热", "", "新瓶成型"];
    const nodes = labels.map((label, index) => addTemplateNode(
      chart.nodes,
      "rectangle",
      390,
      32 + index * 76,
      label,
      {
        bounds: { x: 390, y: 32 + index * 76, width: 190, height: 42 },
        ...(label ? {} : { children: [createFlowChartBlank()] }),
      },
    ));
    nodes.slice(0, -1).forEach((node, index) => {
      const next = nodes[index + 1];
      chart.edges.push(createFlowChartEdge(node._key, next._key, {
        arrow: "none",
        route: "orthogonal",
        source: { nodeKey: node._key, anchor: "left" },
        target: { nodeKey: next._key, anchor: "left" },
        waypoints: [
          { x: 340, y: node.bounds.y + node.bounds.height / 2 },
          { x: 340, y: next.bounds.y + next.bounds.height / 2 },
        ],
      }));
    });
    return chart;
  }

  if (template === "branch") {
    const start = addTemplateNode(chart.nodes, "roundedRectangle", 390, 48, "提交申请");
    const review = addTemplateNode(chart.nodes, "rectangle", 390, 168, "检查资格信息");
    const decision = addTemplateNode(chart.nodes, "diamond", 405, 292, "是否通过");
    const left = addTemplateNode(chart.nodes, "roundedRectangle", 190, 452, "", {
      children: [createFlowChartBlank()],
    });
    const right = addTemplateNode(chart.nodes, "roundedRectangle", 590, 452, "申请拒绝");
    const leftResult = addTemplateNode(chart.nodes, "rectangle", 220, 560, "可调节", {
      bounds: { x: 220, y: 560, width: 120, height: 48 },
    });
    const rightResult = addTemplateNode(chart.nodes, "rectangle", 620, 560, "资料不全", {
      bounds: { x: 620, y: 560, width: 120, height: 48 },
    });
    chart.edges.push(createFlowChartEdge(start._key, review._key));
    chart.edges.push(createFlowChartEdge(review._key, decision._key));
    chart.edges.push(createFlowChartEdge(decision._key, left._key, {
      source: { nodeKey: decision._key, anchor: "left" },
      target: { nodeKey: left._key, anchor: "top" },
    }));
    chart.edges.push(createFlowChartEdge(decision._key, right._key, {
      source: { nodeKey: decision._key, anchor: "right" },
      target: { nodeKey: right._key, anchor: "top" },
    }));
    chart.edges.push(createFlowChartEdge(left._key, leftResult._key));
    chart.edges.push(createFlowChartEdge(right._key, rightResult._key));
    return chart;
  }

  if (template === "cycle") {
    const top = addTemplateNode(chart.nodes, "roundedRectangle", 390, 44, "阶段一");
    const right = addTemplateNode(chart.nodes, "roundedRectangle", 650, 260, "阶段二");
    const bottom = addTemplateNode(chart.nodes, "roundedRectangle", 390, 476, "阶段三");
    const left = addTemplateNode(chart.nodes, "roundedRectangle", 130, 260, "阶段四");
    chart.edges.push(createFlowChartEdge(top._key, right._key, {
      route: "bezier",
      source: { nodeKey: top._key, anchor: "right" },
      target: { nodeKey: right._key, anchor: "top" },
      waypoints: [{ x: 680, y: 80 }],
    }));
    chart.edges.push(createFlowChartEdge(right._key, bottom._key, {
      route: "bezier",
      source: { nodeKey: right._key, anchor: "bottom" },
      target: { nodeKey: bottom._key, anchor: "right" },
      waypoints: [{ x: 680, y: 520 }],
    }));
    chart.edges.push(createFlowChartEdge(bottom._key, left._key, {
      route: "bezier",
      source: { nodeKey: bottom._key, anchor: "left" },
      target: { nodeKey: left._key, anchor: "bottom" },
      waypoints: [{ x: 100, y: 520 }],
    }));
    chart.edges.push(createFlowChartEdge(left._key, top._key, {
      route: "bezier",
      source: { nodeKey: left._key, anchor: "top" },
      target: { nodeKey: top._key, anchor: "left" },
      waypoints: [{ x: 100, y: 80 }],
    }));
    chart.edges.push(createFlowChartEdge(left._key, right._key, {
      route: "straight",
      source: { nodeKey: left._key, anchor: "right" },
      target: { nodeKey: right._key, anchor: "left" },
      label: {
        position: 0.5,
        offsetX: 0,
        offsetY: -12,
        children: [createFlowChartBlank()],
        markDefs: [],
      },
    }));
    return chart;
  }

  const top = addTemplateNode(chart.nodes, "none", 350, 28, "CR mimetic", {
    bounds: { x: 350, y: 28, width: 260, height: 42 },
  });
  const blank = createFlowChartBlank();
  const processed = addTemplateNode(chart.nodes, "none", 320, 116, "", {
    bounds: { x: 320, y: 116, width: 320, height: 56 },
    children: [
      { _type: "span", _key: generateFlowChartKey("span"), text: "less ", marks: [] },
      blank,
      { _type: "span", _key: generateFlowChartKey("span"), text: " is processed", marks: [] },
    ],
  });
  const decrease = addTemplateNode(chart.nodes, "none", 320, 218, "production of ATP is decreased", {
    bounds: { x: 320, y: 218, width: 320, height: 48 },
  });
  const leftTheory = addTemplateNode(chart.nodes, "none", 90, 344, "", {
    bounds: { x: 90, y: 344, width: 330, height: 112 },
    children: [
      { _type: "span", _key: generateFlowChartKey("span"), text: "Theory 1:", marks: ["strong"] },
      { _type: "span", _key: generateFlowChartKey("span"), text: "\ncells less damaged by disease because\nfewer ", marks: [] },
      createFlowChartBlank(),
      { _type: "span", _key: generateFlowChartKey("span"), text: " are emitted", marks: [] },
    ],
  });
  const rightTheory = addTemplateNode(chart.nodes, "none", 540, 344, "", {
    bounds: { x: 540, y: 344, width: 330, height: 112 },
    children: [
      { _type: "span", _key: generateFlowChartKey("span"), text: "Theory 2:", marks: ["strong"] },
      { _type: "span", _key: generateFlowChartKey("span"), text: "\ncells focus on ", marks: [] },
      createFlowChartBlank(),
      { _type: "span", _key: generateFlowChartKey("span"), text: " because\nfood is in short supply", marks: [] },
    ],
  });
  chart.edges.push(createFlowChartEdge(top._key, processed._key, { route: "straight" }));
  chart.edges.push(createFlowChartEdge(processed._key, decrease._key, { route: "straight" }));
  chart.edges.push(createFlowChartEdge(decrease._key, leftTheory._key, {
    route: "straight",
    source: { nodeKey: decrease._key, anchor: "bottom" },
    target: { nodeKey: leftTheory._key, anchor: "top" },
  }));
  chart.edges.push(createFlowChartEdge(decrease._key, rightTheory._key, {
    route: "straight",
    source: { nodeKey: decrease._key, anchor: "bottom" },
    target: { nodeKey: rightTheory._key, anchor: "top" },
  }));
  return chart;
}

export function createFlowChartBlank(): FlowChartBlank {
  const id = generateFlowChartKey("fb");
  return {
    _type: "normalBlank",
    _key: generateFlowChartKey("blank"),
    id,
    presentation: "dotted",
    minWidth: 96,
    placeholder: "",
    answer: "",
    acceptedAnswers: [],
    allowDrag: true,
    allowInput: true,
  };
}

export function flowChartChildrenToExpression(children: FlowChartInline[] = []): string {
  return children.map((child: any) => {
    if (child?._type === "normalBlank") return `{{${child.id}}}`;
    return String(child?.text || "");
  }).join("");
}

export function flowChartExpressionToChildren(
  expression: string,
  previousChildren: FlowChartInline[] = [],
): FlowChartInline[] {
  const previousBlanks = new Map(
    previousChildren
      .filter((child: any) => child?._type === "normalBlank")
      .map((child: any) => [String(child.id), child]),
  );
  const children: FlowChartInline[] = [];
  const matcher = /\{\{([^{}]+)\}\}/g;
  let cursor = 0;
  let match: RegExpExecArray | null;
  while ((match = matcher.exec(String(expression || "")))) {
    if (match.index > cursor) {
      children.push({
        _type: "span",
        _key: generateFlowChartKey("span"),
        text: expression.slice(cursor, match.index),
        marks: [],
      });
    }
    const id = match[1].trim();
    if (id) {
      children.push(previousBlanks.get(id) || {
        ...createFlowChartBlank(),
        id,
      });
    }
    cursor = match.index + match[0].length;
  }
  if (cursor < expression.length) {
    children.push({
      _type: "span",
      _key: generateFlowChartKey("span"),
      text: expression.slice(cursor),
      marks: [],
    });
  }
  return children;
}

export function getFlowChartBlanks(chartInput: any): FlowChartBlank[] {
  const chart = normalizeFlowChart(chartInput);
  const blanks: FlowChartBlank[] = [];
  chart.nodes.forEach((node) => {
    node.children.forEach((child: any) => {
      if (child?._type === "normalBlank") blanks.push(child as FlowChartBlank);
    });
  });
  chart.edges.forEach((edge) => {
    edge.label?.children?.forEach((child: any) => {
      if (child?._type === "normalBlank") blanks.push(child as FlowChartBlank);
    });
  });
  return blanks;
}

export function getFlowChartNodeAnchor(
  node: FlowChartNodeData,
  anchor: FlowChartAnchor,
  other?: FlowChartPoint,
): FlowChartPoint {
  const { x, y, width, height } = node.bounds;
  let resolved = anchor;
  if (anchor === "auto" && other) {
    const dx = other.x - (x + width / 2);
    const dy = other.y - (y + height / 2);
    resolved = Math.abs(dx) > Math.abs(dy)
      ? dx >= 0 ? "right" : "left"
      : dy >= 0 ? "bottom" : "top";
  }
  if (resolved === "top") return { x: x + width / 2, y };
  if (resolved === "right") return { x: x + width, y: y + height / 2 };
  if (resolved === "left") return { x, y: y + height / 2 };
  return { x: x + width / 2, y: y + height };
}

function resolveEdgePoints(edge: FlowChartEdgeData, nodes: FlowChartNodeData[]) {
  const sourceNode = nodes.find((node) => node._key === edge.source.nodeKey);
  const targetNode = nodes.find((node) => node._key === edge.target.nodeKey);
  if (!sourceNode || !targetNode) return null;
  const sourceCenter = {
    x: sourceNode.bounds.x + sourceNode.bounds.width / 2,
    y: sourceNode.bounds.y + sourceNode.bounds.height / 2,
  };
  const targetCenter = {
    x: targetNode.bounds.x + targetNode.bounds.width / 2,
    y: targetNode.bounds.y + targetNode.bounds.height / 2,
  };
  return {
    source: getFlowChartNodeAnchor(sourceNode, edge.source.anchor, targetCenter),
    target: getFlowChartNodeAnchor(targetNode, edge.target.anchor, sourceCenter),
  };
}

export function getFlowChartEdgePath(edge: FlowChartEdgeData, nodes: FlowChartNodeData[]): string {
  const points = resolveEdgePoints(edge, nodes);
  if (!points) return "";
  const { source, target } = points;
  const waypoints = Array.isArray(edge.waypoints) ? edge.waypoints : [];

  if (edge.route === "straight") return `M ${source.x} ${source.y} L ${target.x} ${target.y}`;
  if (edge.route === "bezier") {
    if (waypoints.length >= 2) {
      return `M ${source.x} ${source.y} C ${waypoints[0].x} ${waypoints[0].y}, ${waypoints[1].x} ${waypoints[1].y}, ${target.x} ${target.y}`;
    }
    if (waypoints.length === 1) {
      return `M ${source.x} ${source.y} Q ${waypoints[0].x} ${waypoints[0].y}, ${target.x} ${target.y}`;
    }
    const delta = Math.max(60, Math.hypot(target.x - source.x, target.y - source.y) * 0.35);
    const sourceControl = { ...source };
    const targetControl = { ...target };
    if (edge.source.anchor === "left") sourceControl.x -= delta;
    else if (edge.source.anchor === "right") sourceControl.x += delta;
    else if (edge.source.anchor === "top") sourceControl.y -= delta;
    else sourceControl.y += delta;
    if (edge.target.anchor === "left") targetControl.x -= delta;
    else if (edge.target.anchor === "right") targetControl.x += delta;
    else if (edge.target.anchor === "bottom") targetControl.y += delta;
    else targetControl.y -= delta;
    return `M ${source.x} ${source.y} C ${sourceControl.x} ${sourceControl.y}, ${targetControl.x} ${targetControl.y}, ${target.x} ${target.y}`;
  }

  if (waypoints.length) {
    return `M ${source.x} ${source.y} ${waypoints.map((point) => `L ${point.x} ${point.y}`).join(" ")} L ${target.x} ${target.y}`;
  }
  const horizontal = ["left", "right"].includes(edge.source.anchor)
    || ["left", "right"].includes(edge.target.anchor);
  if (horizontal) {
    const middleX = (source.x + target.x) / 2;
    return `M ${source.x} ${source.y} L ${middleX} ${source.y} L ${middleX} ${target.y} L ${target.x} ${target.y}`;
  }
  const middleY = (source.y + target.y) / 2;
  return `M ${source.x} ${source.y} L ${source.x} ${middleY} L ${target.x} ${middleY} L ${target.x} ${target.y}`;
}

export function getFlowChartEdgeLabelPoint(
  edge: FlowChartEdgeData,
  nodes: FlowChartNodeData[],
): FlowChartPoint {
  const points = resolveEdgePoints(edge, nodes);
  if (!points) return { x: 0, y: 0 };
  const position = Math.min(1, Math.max(0, Number(edge.label?.position ?? 0.5)));
  const waypoints = edge.waypoints || [];
  let x = points.source.x + (points.target.x - points.source.x) * position;
  let y = points.source.y + (points.target.y - points.source.y) * position;
  if (edge.route === "bezier" && waypoints.length === 1) {
    const control = waypoints[0];
    const inverse = 1 - position;
    x = inverse * inverse * points.source.x + 2 * inverse * position * control.x + position * position * points.target.x;
    y = inverse * inverse * points.source.y + 2 * inverse * position * control.y + position * position * points.target.y;
  } else if (waypoints.length) {
    const middle = waypoints[Math.floor((waypoints.length - 1) / 2)];
    x = middle.x;
    y = middle.y;
  }
  return {
    x: x + Number(edge.label?.offsetX || 0),
    y: y + Number(edge.label?.offsetY || 0),
  };
}

export function getFlowChartInlineText(children: FlowChartInline[] = []): string {
  return children.map((child: any) => {
    if (child?._type === "normalBlank") return String(child.answer || child.id || "");
    return String(child?.text || child?.value || "");
  }).join("");
}
