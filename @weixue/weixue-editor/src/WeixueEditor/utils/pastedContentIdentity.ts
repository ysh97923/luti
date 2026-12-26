import type { PastedIdentityMapping } from "../plugin/types";
import type { JSONContent } from "@tiptap/core";
import { Fragment, Slice } from "@tiptap/pm/model";
import { normalizeFlowChart } from "./flowChart";

const KEYED_NODE_TYPES = new Set([
  "paragraph",
  "heading",
  "blockquote",
  "listItem",
  "image",
  "audio",
  "video",
  "columns",
  "column",
  "latexFormula",
  "flowChart",
  "flowChartStep",
  "table",
  "tableRow",
  "tableCell",
  "tableHeader",
]);

const NODE_ID_PREFIXES: Record<string, string> = {
  blank: "blank",
  wordBlank: "wb",
  insertSquare: "sq",
  paragraphMarker: "parag",
  normalBlank: "nb",
};

interface IdentityState {
  mappings: PastedIdentityMapping[];
  usedKeys: Set<string>;
  usedIds: Set<string>;
  maxIdByPrefix: Map<string, number>;
  highlightIds: Map<string, string>;
  contentOptionKeys: Map<string, string>;
  contentOptionIds: Map<string, string>;
}

function asNonEmptyString(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const normalized = value.trim();
  return normalized || null;
}

function registerId(state: IdentityState, value: unknown) {
  const id = asNonEmptyString(value);
  if (!id) return;

  state.usedIds.add(id);
  const match = /^(.*)-(\d+)$/.exec(id);
  if (!match) return;

  const prefix = match[1];
  const number = Number(match[2]);
  if (!Number.isFinite(number)) return;
  state.maxIdByPrefix.set(prefix, Math.max(state.maxIdByPrefix.get(prefix) || 0, number));
}

function getContentOptionGroups(attrs: Record<string, any>): Record<string, any>[] {
  if (Array.isArray(attrs.groups) && attrs.groups.length) return attrs.groups;
  return [attrs];
}

function collectContentOptionIdentities(state: IdentityState, attrs: Record<string, any>) {
  getContentOptionGroups(attrs).forEach((group) => {
    const key = asNonEmptyString(group?._key || group?.key);
    if (key) state.usedKeys.add(key);
    if (Array.isArray(group?.options)) {
      group.options.forEach((option: any) => registerId(state, option?.id));
    }
  });
}

function collectFlowChartIdentities(state: IdentityState, chartInput: any) {
  if (!chartInput) return;
  const chart = normalizeFlowChart(chartInput);
  state.usedKeys.add(chart._key);
  chart.nodes.forEach((node) => {
    state.usedKeys.add(node._key);
    node.children.forEach((child: any) => {
      const key = asNonEmptyString(child?._key);
      if (key) state.usedKeys.add(key);
      if (child?._type === "normalBlank") registerId(state, child.id);
    });
  });
  chart.edges.forEach((edge) => {
    state.usedKeys.add(edge._key);
    edge.label?.children?.forEach((child: any) => {
      const key = asNonEmptyString(child?._key);
      if (key) state.usedKeys.add(key);
      if (child?._type === "normalBlank") registerId(state, child.id);
    });
  });
  chart.answerBank.forEach((item) => state.usedKeys.add(item._key));
}

function collectImageBlankIdentities(state: IdentityState, attrs: Record<string, any>) {
  if (!Array.isArray(attrs?.blanks)) return;
  attrs.blanks.forEach((blank: any) => {
    const key = asNonEmptyString(blank?._key);
    if (key) state.usedKeys.add(key);
    registerId(state, blank?.id);
  });
}

function createIdentityState(doc: any): IdentityState {
  const state: IdentityState = {
    mappings: [],
    usedKeys: new Set(),
    usedIds: new Set(),
    maxIdByPrefix: new Map(),
    highlightIds: new Map(),
    contentOptionKeys: new Map(),
    contentOptionIds: new Map(),
  };

  doc?.descendants?.((node: any) => {
    const key = asNonEmptyString(node.attrs?._key);
    if (key) state.usedKeys.add(key);
    registerId(state, node.attrs?.id);
    if (node.type?.name === "flowChart") collectFlowChartIdentities(state, node.attrs?.chart);
    if (node.type?.name === "image") collectImageBlankIdentities(state, node.attrs || {});

    node.marks?.forEach((mark: any) => {
      if (mark.type?.name === "questionHighlight") registerId(state, mark.attrs?.id);
      if (mark.type?.name === "contentOptionBlock") {
        collectContentOptionIdentities(state, mark.attrs || {});
      }
    });
  });

  return state;
}

function createKey(state: IdentityState): string {
  let key = "";
  do {
    key = Math.random().toString(36).substring(2, 10);
  } while (!key || state.usedKeys.has(key));
  state.usedKeys.add(key);
  return key;
}

function createId(state: IdentityState, prefix: string): string {
  let next = (state.maxIdByPrefix.get(prefix) || 0) + 1;
  let id = `${prefix}-${String(next).padStart(3, "0")}`;

  while (state.usedIds.has(id)) {
    next += 1;
    id = `${prefix}-${String(next).padStart(3, "0")}`;
  }

  state.maxIdByPrefix.set(prefix, next);
  state.usedIds.add(id);
  return id;
}

function mappedIdentity(
  map: Map<string, string>,
  source: unknown,
  create: () => string,
  fallbackKey: string,
): string {
  const mapKey = asNonEmptyString(source) || fallbackKey;
  const existing = map.get(mapKey);
  if (existing) return existing;

  const next = create();
  map.set(mapKey, next);
  return next;
}

function rekeyContentOptionAttrs(state: IdentityState, attrs: Record<string, any>) {
  const sourceGroups = getContentOptionGroups(attrs);
  const groups = sourceGroups.map((sourceGroup, groupIndex) => {
    const group = { ...sourceGroup };
    const sourceKey = asNonEmptyString(group._key || group.key);
    const signature = sourceKey || JSON.stringify([
      group.name || "",
      group.range_content || "",
      group.options || [],
      groupIndex,
    ]);
    const nextKey = mappedIdentity(
      state.contentOptionKeys,
      sourceKey,
      () => createKey(state),
      `missing-content-option:${signature}`,
    );

    group._key = nextKey;
    if ("key" in group) group.key = nextKey;
    if (Array.isArray(group.options)) {
      group.options = group.options.map((sourceOption: any, optionIndex: number) => {
        const option = { ...sourceOption };
        const sourceId = asNonEmptyString(option.id);
        const optionMapKey = `${signature}:${sourceId || optionIndex}`;
        option.id = mappedIdentity(
          state.contentOptionIds,
          optionMapKey,
          () => createId(state, "copt"),
          optionMapKey,
        );
        return option;
      });
    }
    return group;
  });

  return {
    ...attrs,
    ...groups[0],
    groups,
  };
}

function rekeyMark(state: IdentityState, mark: any, markIndex: number) {
  if (!mark?.attrs) return mark;

  if (mark.type === "questionHighlight") {
    const sourceId = asNonEmptyString(mark.attrs.id);
    return {
      ...mark,
      attrs: {
        ...mark.attrs,
        id: mappedIdentity(
          state.highlightIds,
          sourceId,
          () => createId(state, "high"),
          `missing-highlight:${markIndex}`,
        ),
      },
    };
  }

  if (mark.type === "contentOptionBlock") {
    return {
      ...mark,
      attrs: rekeyContentOptionAttrs(state, mark.attrs),
    };
  }

  return mark;
}

function rekeyNode(state: IdentityState, node: JSONContent, path: number[]): JSONContent {
  const attrs = node.attrs ? { ...node.attrs } : undefined;
  if (attrs && (KEYED_NODE_TYPES.has(node.type || "") || "_key" in attrs)) {
    attrs._key = createKey(state);
  }

  const idPrefix = node.type ? NODE_ID_PREFIXES[node.type] : undefined;
  if (attrs && idPrefix) attrs.id = createId(state, idPrefix);
  if (attrs && node.type === "flowChart" && attrs.chart) {
    const chart = normalizeFlowChart(attrs.chart);
    const nodeKeyMap = new Map<string, string>();
    chart.nodes.forEach((flowNode) => nodeKeyMap.set(flowNode._key, createKey(state)));
    const rekeyInline = (child: any) => ({
      ...child,
      _key: createKey(state),
      ...(child?._type === "normalBlank" ? { id: createId(state, "fb") } : {}),
      ...(child?._type === "wordBlank" ? {
        id: createId(state, "wb"),
        ...(Array.isArray(child.options) ? {
          options: child.options.map((option: any) => ({ ...option, _key: createKey(state) })),
        } : {}),
      } : {}),
    });
    const nextChart = {
      ...chart,
      _key: attrs._key,
      nodes: chart.nodes.map((flowNode) => ({
        ...flowNode,
        _key: nodeKeyMap.get(flowNode._key)!,
        children: flowNode.children.map(rekeyInline),
      })),
      edges: chart.edges.map((edge) => ({
        ...edge,
        _key: createKey(state),
        source: { ...edge.source, nodeKey: nodeKeyMap.get(edge.source.nodeKey)! },
        target: { ...edge.target, nodeKey: nodeKeyMap.get(edge.target.nodeKey)! },
        ...(edge.label ? {
          label: { ...edge.label, children: edge.label.children.map(rekeyInline) },
        } : {}),
      })),
      answerBank: chart.answerBank.map((item) => ({ ...item, _key: createKey(state) })),
    };
    attrs.chart = nextChart;
  }

  if (attrs && node.type === "image" && Array.isArray(attrs.blanks)) {
    attrs.blanks = attrs.blanks.map((blank: any) => ({
      ...blank,
      _key: createKey(state),
      id: createId(state, "image-blank"),
    }));
  }

  state.mappings.push({path:[...path],type:node.type || '',sourceKey:node.attrs?._key,targetKey:attrs?._key,sourceId:node.attrs?.id,targetId:attrs?.id});
  return {
    ...node,
    ...(attrs ? { attrs } : {}),
    ...(node.marks
      ? { marks: node.marks.map((mark, markIndex) => rekeyMark(state, mark, markIndex)) }
      : {}),
    ...(node.content
      ? { content: node.content.map((child,index) => rekeyNode(state, child, [...path,index])) }
      : {}),
  };
}

/**
 * 粘贴内容是新实体：为其中所有可定位节点和业务交互标识生成新值。
 * 同一个高亮/内容选项跨多个文本节点时会复用同一组新标识，保持引用关系。
 */
export function regeneratePastedContentIdentities(
  content: JSONContent[],
  existingDoc: any,
  repair?: (content: JSONContent[], mappings: readonly PastedIdentityMapping[]) => JSONContent[] | null,
): JSONContent[] {
  const state = createIdentityState(existingDoc);
  const result=content.map((node,index) => rekeyNode(state, node, [index]));
  return repair ? repair(result,state.mappings) || [] : result;
}

export function regeneratePastedSliceIdentities(slice: Slice, existingDoc: any, repair?: (content: JSONContent[], mappings: readonly PastedIdentityMapping[]) => JSONContent[] | null): Slice {
  const content = regeneratePastedContentIdentities(
    (slice.content.toJSON() || []) as JSONContent[],
    existingDoc,
    repair,
  );
  if (!content.length) return Slice.empty;
  return new Slice(Fragment.fromJSON(existingDoc.type.schema, content), slice.openStart, slice.openEnd);
}
