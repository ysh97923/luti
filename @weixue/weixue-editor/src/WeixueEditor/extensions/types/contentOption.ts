import { Mark, mergeAttributes } from "@tiptap/core";
import { Plugin, PluginKey } from "@tiptap/pm/state";
import { Decoration, DecorationSet } from "@tiptap/pm/view";
import { registerTransformer } from "../../utils/transformerRegistry";

export type ContentOptionMode = "single" | "multiple";
export type ContentOptionGranularity = "sentence" | "word";

export interface ContentOptionItem {
  id: string;
  text: string;
  is_right: boolean;
  start?: number;
  end?: number;
}

export interface ContentOptionStyles {
  variant?: string;
  mark?: {
    backgroundColor?: string;
    underlineColor?: string;
    color?: string;
    fontWeight?: number | string;
  };
  tag?: {
    backgroundColor?: string;
    borderColor?: string;
    color?: string;
  };
  option?: {
    normal?: {
      backgroundColor?: string;
      borderColor?: string;
      color?: string;
    };
    right?: {
      backgroundColor?: string;
      borderColor?: string;
      color?: string;
    };
  };
}

export interface ContentOptionBlockData {
  _type: "contentOptionBlock";
  _key: string;
  name: string;
  mode: ContentOptionMode;
  granularity: ContentOptionGranularity;
  range_content: string;
  options: ContentOptionItem[];
  styles: ContentOptionStyles;
}

export interface ContentOptionBlockMarkAttrs extends Partial<ContentOptionBlockData> {
  groups?: ContentOptionBlockData[];
}

export interface ContentOptionTextRange {
  start: number;
  end: number;
}

export interface ContentOptionLaneRange extends ContentOptionTextRange {
  group: ContentOptionBlockData;
  lane: number;
}

const STYLE_PRESETS = [
  {
    variant: "blue",
    markBg: "rgba(219, 234, 254, 0.5)",
    line: "#60a5fa",
    text: "#1e3a8a",
    tagBg: "#eff6ff",
    tagBorder: "#93c5fd",
    tagText: "#1d4ed8",
  },
  {
    variant: "green",
    markBg: "rgba(220, 252, 231, 0.48)",
    line: "#4ade80",
    text: "#14532d",
    tagBg: "#f0fdf4",
    tagBorder: "#86efac",
    tagText: "#166534",
  },
  {
    variant: "amber",
    markBg: "rgba(254, 243, 199, 0.52)",
    line: "#f59e0b",
    text: "#7c2d12",
    tagBg: "#fffbeb",
    tagBorder: "#fbbf24",
    tagText: "#b45309",
  },
  {
    variant: "rose",
    markBg: "rgba(255, 228, 230, 0.5)",
    line: "#fb7185",
    text: "#881337",
    tagBg: "#fff1f2",
    tagBorder: "#fda4af",
    tagText: "#be123c",
  },
];

function generateKey(): string {
  return Math.random().toString(36).substring(2, 10);
}

function safeParse(value: unknown): any {
  if (!value || typeof value !== "string") return null;
  try {
    return JSON.parse(value);
  } catch {
    return null;
  }
}

function toCssValue(value: string | number | undefined): string | undefined {
  if (value === undefined || value === null || value === "") return undefined;
  return String(value);
}

function rangesOverlap(a: ContentOptionTextRange, b: ContentOptionTextRange): boolean {
  return a.start < b.end && b.start < a.end;
}

function compactText(value: string): string {
  return String(value || "").replace(/\s+/g, " ").trim();
}

export function getContentOptionInlineText(node: any): string {
  if (!node) return "";
  if (node.isText) return String(node.text || "");
  if (node.type?.name === "latexFormula") {
    return String(node.attrs?.latex || node.attrs?.title || "");
  }
  return "";
}

function isContentOptionInlineNode(node: any): boolean {
  return Boolean(getContentOptionInlineText(node));
}

function getInlineNodeRange(node: any, pos: number): ContentOptionTextRange {
  return {
    start: pos,
    end: pos + (node.isText ? String(node.text || "").length : node.nodeSize),
  };
}

function mergeRanges(ranges: ContentOptionTextRange[]): ContentOptionTextRange[] {
  const sorted = ranges
    .filter((range) => range.end > range.start)
    .sort((a, b) => a.start - b.start || a.end - b.end);
  const merged: ContentOptionTextRange[] = [];

  sorted.forEach((range) => {
    const last = merged[merged.length - 1];
    if (!last || range.start > last.end) {
      merged.push({ ...range });
      return;
    }
    last.end = Math.max(last.end, range.end);
  });

  return merged;
}

function splitInlineDecorationRanges(
  text: string,
  baseFrom: number,
  segmentFrom: number,
  segmentTo: number,
): ContentOptionTextRange[] {
  const localStart = Math.max(0, segmentFrom - baseFrom);
  const localEnd = Math.min(text.length, segmentTo - baseFrom);
  const source = text.slice(localStart, localEnd);
  const ranges: ContentOptionTextRange[] = [];
  const pattern = /\S+\s*|\s+/g;
  let match = pattern.exec(source);

  while (match) {
    const start = segmentFrom + match.index;
    const end = start + match[0].length;
    if (end > start) ranges.push({ start, end });
    match = pattern.exec(source);
  }

  return ranges.length ? ranges : [{ start: segmentFrom, end: segmentTo }];
}

export function getContentOptionGroups(input: any): ContentOptionBlockData[] {
  const rawGroups = Array.isArray(input?.groups) ? input.groups : null;
  const groups = rawGroups?.length ? rawGroups : [input];
  const map = new Map<string, ContentOptionBlockData>();

  groups.forEach((group: any) => {
    if (!group) return;
    const normalized = normalizeContentOptionBlock(group);
    map.set(normalized._key, normalized);
  });

  return Array.from(map.values());
}

function mergeContentOptionGroups(...groupLists: ContentOptionBlockData[][]): ContentOptionBlockData[] {
  const map = new Map<string, ContentOptionBlockData>();
  groupLists.flat().forEach((group) => {
    const normalized = normalizeContentOptionBlock(group);
    map.set(normalized._key, normalized);
  });
  return Array.from(map.values());
}

function getNodeContentOptionGroups(node: any, markType: any): ContentOptionBlockData[] {
  const groups: ContentOptionBlockData[] = [];
  (node.marks || []).forEach((mark: any) => {
    if (mark.type !== markType) return;
    groups.push(...getContentOptionGroups(mark.attrs));
  });
  return mergeContentOptionGroups(groups);
}

export function getContentOptionPalette(styles: ContentOptionStyles = {}) {
  const mark = styles.mark || {};
  const tag = styles.tag || {};
  return {
    hoverBg: toCssValue(mark.backgroundColor || tag.backgroundColor) || "rgba(219, 234, 254, 0.5)",
    line: toCssValue(mark.underlineColor || tag.borderColor) || "#60a5fa",
    text: toCssValue(tag.color || mark.underlineColor) || "#1d4ed8",
    tagBg: toCssValue(tag.backgroundColor || mark.backgroundColor) || "#eff6ff",
    tagBorder: toCssValue(tag.borderColor || mark.underlineColor) || "#93c5fd",
    tagText: toCssValue(tag.color || mark.underlineColor) || "#1d4ed8",
  };
}

export function assignContentOptionLanes<T extends ContentOptionTextRange>(ranges: T[]): Array<T & { lane: number }> {
  const trackEnds: number[] = [];
  return [...ranges]
    .sort((a, b) => a.start - b.start || b.end - a.end)
    .map((range) => {
      let lane = 0;
      while (lane < trackEnds.length && trackEnds[lane] > range.start) {
        lane += 1;
      }
      trackEnds[lane] = range.end;
      return { ...range, lane };
    });
}

export function findContentOptionRightRanges(
  group: ContentOptionBlockData,
  sourceText: string,
): ContentOptionTextRange[] {
  const ranges: ContentOptionTextRange[] = [];
  let cursor = 0;

  group.options.forEach((option) => {
    if (!option.is_right) return;

    if (
      typeof option.start === "number" &&
      typeof option.end === "number" &&
      option.end > option.start
    ) {
      if (option.start >= 0 && option.end <= sourceText.length) {
        ranges.push({ start: option.start, end: option.end });
        return;
      }
    }

    const needle = String(option.text || "");
    if (!needle) return;

    let index = sourceText.indexOf(needle, cursor);
    if (index < 0) {
      index = compactText(sourceText).indexOf(compactText(needle));
      if (index >= 0) {
        const rawIndex = sourceText.indexOf(needle.trim());
        index = rawIndex >= 0 ? rawIndex : -1;
      }
    }
    if (index < 0) return;

    const end = index + needle.length;
    ranges.push({ start: index, end });
    cursor = end;
  });

  return mergeRanges(ranges);
}

export function isContentOptionRightRange(
  ranges: ContentOptionTextRange[],
  start: number,
  end: number,
): boolean {
  return ranges.some((range) => rangesOverlap(range, { start, end }));
}

export function contentOptionLineStyle(
  group: ContentOptionBlockData,
  lane = 0,
  isRight = false,
): string {
  const palette = getContentOptionPalette(group.styles);
  const lineSize = isRight ? 4 : 2;
  const laneOffset = lane * 7;
  return [
    `--wxe-copt-hover-bg: ${palette.hoverBg}`,
    `--wxe-copt-line: ${palette.line}`,
    `--wxe-copt-line-size: ${lineSize}px`,
    `--wxe-copt-lane-offset: ${laneOffset}px`,
    `--wxe-copt-track-space: ${laneOffset + lineSize + 3}px`,
    `--wxe-copt-tag-bg: ${palette.tagBg}`,
    `--wxe-copt-tag-border: ${palette.tagBorder}`,
    `--wxe-copt-tag-text: ${palette.tagText}`,
  ].join("; ");
}

export function contentOptionLinesStyle(
  lines: Array<{ group: ContentOptionBlockData; lane: number; isRight?: boolean }>,
  trackSpaceOverride?: number,
): string {
  const normalized = lines.length ? lines : [];
  const backgroundImages: string[] = [];
  const backgroundSizes: string[] = [];
  const backgroundPositions: string[] = [];
  let trackSpace = trackSpaceOverride || 5;
  let hoverBg = "rgba(219, 234, 254, 0.5)";

  normalized
    .slice()
    .sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key))
    .forEach((line, index) => {
      const palette = getContentOptionPalette(line.group.styles);
      const lineSize = line.isRight ? 4 : 2;
      const laneOffset = line.lane * 7;
      if (index === 0) hoverBg = palette.hoverBg;
      trackSpace = Math.max(trackSpace, laneOffset + lineSize + 3);
      backgroundImages.push(`linear-gradient(${palette.line}, ${palette.line})`);
      backgroundSizes.push(`100% ${lineSize}px`);
      backgroundPositions.push(`0 calc(100% - ${laneOffset + lineSize}px)`);
    });

  return [
    `--wxe-copt-hover-bg: ${hoverBg}`,
    `--wxe-copt-track-space: ${trackSpace}px`,
    `background-image: ${backgroundImages.join(", ")}`,
    `background-size: ${backgroundSizes.join(", ")}`,
    `background-position: ${backgroundPositions.join(", ")}`,
  ].join("; ");
}

export function contentOptionTagStyle(group: ContentOptionBlockData): string {
  const palette = getContentOptionPalette(group.styles);
  return [
    `--wxe-copt-hover-bg: ${palette.hoverBg}`,
    `--wxe-copt-line: ${palette.line}`,
    `--wxe-copt-tag-bg: ${palette.tagBg}`,
    `--wxe-copt-tag-border: ${palette.tagBorder}`,
    `--wxe-copt-tag-text: ${palette.tagText}`,
    `background-color: ${palette.tagBg}`,
    `border-color: ${palette.tagBorder}`,
    `color: ${palette.tagText}`,
  ].join("; ");
}

function createContentOptionLabel(group: ContentOptionBlockData): HTMLElement {
  const tag = document.createElement("span");
  tag.className = "WXE-content-option-tag";
  tag.contentEditable = "false";
  tag.setAttribute("data-type", "content-option-block");
  tag.setAttribute("data-content-option-label", "");
  tag.setAttribute("data-content-option-key", group._key);
  tag.setAttribute("data-content-option-name", group.name);
  tag.setAttribute("data-content-option", JSON.stringify(group));
  tag.setAttribute("data-mode", group.mode);
  tag.setAttribute("title", group.name || group._key);
  tag.setAttribute("style", contentOptionTagStyle(group));

  const text = document.createElement("span");
  text.className = "WXE-content-option-tag-text";
  text.textContent = group._key || group.name;
  tag.appendChild(text);

  const remove = document.createElement("span");
  remove.className = "WXE-content-option-tag-remove";
  remove.setAttribute("data-content-option-remove", group._key);
  remove.textContent = "×";
  tag.appendChild(remove);

  return tag;
}

function createContentOptionLabels(
  items: Array<{ group: ContentOptionBlockData; lane: number; end: number; isRight?: boolean }>,
): HTMLElement {
  const sortedItems = items.sort(
    (a, b) => a.lane - b.lane || a.end - b.end || a.group._key.localeCompare(b.group._key),
  );
  const lines = sortedItems.map((item) => ({
    group: item.group,
    lane: item.lane,
    isRight: Boolean(item.isRight),
  }));
  const groups = sortedItems.map((item) => item.group);
  const [primary] = sortedItems;
  const labels = document.createElement("span");
  labels.className = "WXE-content-option-tags";
  labels.contentEditable = "false";
  if (primary) {
    labels.setAttribute("data-type", "content-option-block");
    labels.setAttribute("data-content-option-label", "");
    labels.setAttribute("data-content-option-key", primary.group._key);
    labels.setAttribute("data-content-option-keys", groups.map((group) => group._key).join(" "));
    labels.setAttribute(
      "data-content-option-lines",
      JSON.stringify(
        lines.map((line) => ({
          key: line.group._key,
          lane: line.lane,
          isRight: Boolean(line.isRight),
          lineSize: line.isRight ? 4 : 2,
        })),
      ),
    );
    labels.setAttribute("data-content-option-name", primary.group.name);
    labels.setAttribute("data-content-option", JSON.stringify(primary.group));
    labels.setAttribute("data-content-options", JSON.stringify(groups));
    labels.setAttribute("data-content-option-lane", String(primary.lane));
    labels.setAttribute("data-content-option-count", String(groups.length));
    labels.setAttribute("data-mode", primary.group.mode);
    labels.setAttribute(
      "style",
      `--wxe-copt-hover-bg: ${getContentOptionPalette(primary.group.styles).hoverBg}`,
    );
  }
  groups.forEach((group) => labels.appendChild(createContentOptionLabel(group)));
  return labels;
}

function buildContentOptionDecorationSet(doc: any, markType: any) {
  const groupMap = new Map<
    string,
    {
      group: ContentOptionBlockData;
      start: number;
      end: number;
      fragments: Array<{
        from: number;
        to: number;
        text: string;
        charStart: number;
        charEnd: number;
        isAtom: boolean;
      }>;
    }
  >();

  doc.descendants((node: any, pos: number) => {
    if (!isContentOptionInlineNode(node)) return;

    const text = getContentOptionInlineText(node);
    if (!text) return;

    const groups = getNodeContentOptionGroups(node, markType);
    groups.forEach((group) => {
      const { start: from, end: to } = getInlineNodeRange(node, pos);
      const cached = groupMap.get(group._key) || {
        group,
        start: from,
        end: to,
        fragments: [],
      };

      cached.group = group;
      cached.start = Math.min(cached.start, from);
      cached.end = Math.max(cached.end, to);
      cached.fragments.push({ from, to, text, charStart: 0, charEnd: 0, isAtom: !node.isText });
      groupMap.set(group._key, cached);
    });
  });

  const laneMap = new Map(
    assignContentOptionLanes(
      Array.from(groupMap.values()).map((item) => ({
        key: item.group._key,
        start: item.start,
        end: item.end,
      })),
    ).map((item) => [item.key, item.lane]),
  );
  const trackSpace = Math.max(
    5,
    ...Array.from(laneMap.values()).map((lane) => lane * 7 + 7),
  );

  const decorations: any[] = [];
  const labelsByStart = new Map<
    number,
    Array<{ group: ContentOptionBlockData; lane: number; end: number; isRight?: boolean }>
  >();
  const fragmentLines = new Map<
    string,
    Array<{
      group: ContentOptionBlockData;
      lane: number;
      from: number;
      to: number;
      text: string;
      charStart: number;
      charEnd: number;
      isAtom: boolean;
      rightRanges: ContentOptionTextRange[];
    }>
  >();

  groupMap.forEach((item) => {
    let charCursor = 0;
    item.fragments
      .sort((a, b) => a.from - b.from)
      .forEach((fragment) => {
        fragment.charStart = charCursor;
        fragment.charEnd = charCursor + fragment.text.length;
        charCursor = fragment.charEnd;
      });

    const fullText = item.fragments.map((fragment) => fragment.text).join("");
    const rightRanges = findContentOptionRightRanges(item.group, fullText);
    const lane = laneMap.get(item.group._key) || 0;
    const labels = labelsByStart.get(item.start) || [];
    labels.push({
      group: item.group,
      lane,
      end: item.end,
      isRight: isContentOptionRightRange(rightRanges, 0, Math.min(1, fullText.length)),
    });
    labelsByStart.set(item.start, labels);

    item.fragments.forEach((fragment) => {
      const key = `${fragment.from}:${fragment.to}`;
      const records = fragmentLines.get(key) || [];
      records.push({
        group: item.group,
        lane,
        from: fragment.from,
        to: fragment.to,
        text: fragment.text,
        charStart: fragment.charStart,
        charEnd: fragment.charEnd,
        isAtom: fragment.isAtom,
        rightRanges,
      });
      fragmentLines.set(key, records);
    });
  });

  fragmentLines.forEach((records) => {
    const [{ from, to, text }] = records;
    const boundaries = new Set<number>([from, to]);
    records.forEach((record) => {
      record.rightRanges.forEach((range) => {
        if (!rangesOverlap(range, { start: record.charStart, end: record.charEnd })) return;
        boundaries.add(record.from + Math.max(record.charStart, range.start) - record.charStart);
        boundaries.add(record.from + Math.min(record.charEnd, range.end) - record.charStart);
      });
    });

    if (records.some((record) => record.isAtom)) {
      const lines = records.map((record) => ({
        group: record.group,
        lane: record.lane,
        isRight: isContentOptionRightRange(record.rightRanges, record.charStart, record.charEnd),
      }));
      const sortedLines = lines
        .slice()
        .sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
      const [primary] = sortedLines;
      if (!primary) return;

      decorations.push(
        Decoration.node(from, to, {
          class: `WXE-content-option-line${sortedLines.some((line) => line.isRight) ? " is-right" : ""}`,
          "data-type": "content-option-block",
          "data-content-option-key": primary.group._key,
          "data-content-option-keys": sortedLines.map((line) => line.group._key).join(" "),
          "data-content-option-lines": JSON.stringify(
            sortedLines.map((line) => ({
              key: line.group._key,
              lane: line.lane,
              isRight: Boolean(line.isRight),
              lineSize: line.isRight ? 4 : 2,
            })),
          ),
          "data-content-option-name": primary.group.name,
          "data-content-option": JSON.stringify(primary.group),
          "data-content-option-lane": String(primary.lane),
          "data-content-option-count": String(sortedLines.length),
          style: contentOptionLinesStyle(sortedLines, trackSpace),
        }),
      );
      return;
    }

    const points = Array.from(boundaries).sort((a, b) => a - b);
    for (let i = 0; i < points.length - 1; i += 1) {
      const segmentFrom = points[i];
      const segmentTo = points[i + 1];
      if (segmentTo <= segmentFrom) continue;

      const lines = records.map((record) => {
        const localStart = record.charStart + segmentFrom - record.from;
        const localEnd = record.charStart + segmentTo - record.from;
        return {
          group: record.group,
          lane: record.lane,
          isRight: isContentOptionRightRange(record.rightRanges, localStart, localEnd),
        };
      });
      const sortedLines = lines
        .slice()
        .sort((a, b) => a.lane - b.lane || a.group._key.localeCompare(b.group._key));
      const [primary] = sortedLines;
      if (!primary) continue;

      const attrs = {
        class: `WXE-content-option-line${sortedLines.some((line) => line.isRight) ? " is-right" : ""}`,
        "data-type": "content-option-block",
        "data-content-option-key": primary.group._key,
        "data-content-option-keys": sortedLines.map((line) => line.group._key).join(" "),
        "data-content-option-lines": JSON.stringify(
          sortedLines.map((line) => ({
            key: line.group._key,
            lane: line.lane,
            isRight: Boolean(line.isRight),
            lineSize: line.isRight ? 4 : 2,
          })),
        ),
        "data-content-option-name": primary.group.name,
        "data-content-option": JSON.stringify(primary.group),
        "data-content-option-lane": String(primary.lane),
        "data-content-option-count": String(sortedLines.length),
        style: contentOptionLinesStyle(sortedLines, trackSpace),
      };

      splitInlineDecorationRanges(text, from, segmentFrom, segmentTo).forEach((range) => {
        decorations.push(Decoration.inline(range.start, range.end, attrs));
      });
    }
  });

  labelsByStart.forEach((items, start) => {
    const groups = items
      .slice()
      .sort((a, b) => a.lane - b.lane || a.end - b.end || a.group._key.localeCompare(b.group._key))
      .map((item) => item.group);
    decorations.push(
      Decoration.widget(start, () => createContentOptionLabels(items.slice()), {
        side: -1,
        key: `content-option-labels-${start}-${groups.map((group) => group._key).join("-")}`,
        ignoreSelection: true,
        stopEvent: (event) => {
          const target = event.target as HTMLElement | null;
          return Boolean(target?.closest?.("[data-content-option-label]"));
        },
      }),
    );
  });

  return DecorationSet.create(doc, decorations);
}

export function createDefaultContentOptionStyles(index = 0): ContentOptionStyles {
  const preset = STYLE_PRESETS[Math.abs(index) % STYLE_PRESETS.length];
  return {
    variant: preset.variant,
    mark: {
      backgroundColor: preset.markBg,
      underlineColor: preset.line,
      color: "inherit",
      fontWeight: 600,
    },
    tag: {
      backgroundColor: preset.tagBg,
      borderColor: preset.tagBorder,
      color: preset.tagText,
    },
    option: {
      normal: {
        backgroundColor: "#f8fafc",
        borderColor: "#cbd5e1",
        color: "#334155",
      },
      right: {
        backgroundColor: "#dcfce7",
        borderColor: "#22c55e",
        color: "#166534",
      },
    },
  };
}

export function normalizeContentOptionBlock(input: any): ContentOptionBlockData {
  const styles = input?.styles || createDefaultContentOptionStyles(0);
  const mode = input?.mode === "multiple" ? "multiple" : "single";
  const granularity = input?.granularity === "word" ? "word" : "sentence";
  const options = Array.isArray(input?.options)
    ? input.options.map((option: any) => ({
        id: String(option?.id || ""),
        text: String(option?.text || ""),
        is_right: Boolean(option?.is_right),
        ...(typeof option?.start === "number" ? { start: option.start } : {}),
        ...(typeof option?.end === "number" ? { end: option.end } : {}),
      })).filter((option: ContentOptionItem) => option.id && option.text)
    : [];

  return {
    _type: "contentOptionBlock",
    _key: String(input?._key || input?.key || generateKey()),
    name: String(input?.name || "内容组"),
    mode,
    granularity,
    range_content: String(input?.range_content || input?.content || ""),
    options,
    styles: {
      ...createDefaultContentOptionStyles(0),
      ...styles,
      mark: {
        ...createDefaultContentOptionStyles(0).mark,
        ...(styles?.mark || {}),
      },
      tag: {
        ...createDefaultContentOptionStyles(0).tag,
        ...(styles?.tag || {}),
      },
      option: {
        normal: {
          ...createDefaultContentOptionStyles(0).option?.normal,
          ...(styles?.option?.normal || {}),
        },
        right: {
          ...createDefaultContentOptionStyles(0).option?.right,
          ...(styles?.option?.right || {}),
        },
      },
    },
  };
}

export function contentOptionMarkStyle(styles: ContentOptionStyles): string {
  const palette = getContentOptionPalette(styles);
  const rules = [
    `--wxe-copt-hover-bg: ${palette.hoverBg}`,
    `--wxe-copt-line: ${palette.line}`,
    `--wxe-copt-tag-bg: ${palette.tagBg}`,
    `--wxe-copt-tag-border: ${palette.tagBorder}`,
    `--wxe-copt-tag-text: ${palette.tagText}`,
    "border-radius: 2px",
    "padding: 0 1px",
    "box-decoration-break: clone",
    "-webkit-box-decoration-break: clone",
    "cursor: pointer",
    "transition: background-color 0.15s ease",
  ];
  const mark = styles?.mark || {};
  const color = toCssValue(mark.color);

  rules.push("background-color: transparent");
  if (color && color !== "inherit") rules.push(`color: ${color}`);
  return rules.join("; ");
}

declare module "@tiptap/core" {
  interface Commands<ReturnType> {
    contentOptionBlock: {
      addContentOptionBlock: (options: Partial<ContentOptionBlockData>) => ReturnType;
      insertContentOptionBlock: (options: Partial<ContentOptionBlockData>) => ReturnType;
      updateContentOptionBlock: (options: Partial<ContentOptionBlockData> & { _key: string }) => ReturnType;
      removeContentOptionBlock: (_key: string) => ReturnType;
    };
  }
}

export const ContentOptionBlock = Mark.create({
  name: "contentOptionBlock",
  inclusive: false,
  excludes: "",

  addAttributes() {
    return {
      _key: { default: null },
      name: { default: "" },
      mode: { default: "single" },
      granularity: { default: "sentence" },
      range_content: { default: "" },
      options: { default: [] },
      styles: { default: null },
      groups: { default: null },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'span[data-type="content-option-block"]',
        getAttrs: (node) => {
          const el = node as HTMLElement;
          const payload = safeParse(el.getAttribute("data-content-option"));
          const payloads = safeParse(el.getAttribute("data-content-options"));
          if (Array.isArray(payloads) && payloads.length) {
            const groups = getContentOptionGroups({ groups: payloads });
            return {
              ...groups[0],
              groups,
            };
          }
          const group = normalizeContentOptionBlock({
            ...(payload || {}),
            _key: payload?._key || el.getAttribute("data-content-option-key"),
            name: payload?.name || el.getAttribute("data-content-option-name"),
          });
          return {
            ...group,
            groups: [group],
          };
        },
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    const groups = getContentOptionGroups(HTMLAttributes);
    const data = groups[0] || normalizeContentOptionBlock(HTMLAttributes);
    return [
      "span",
      mergeAttributes({
        "data-type": "content-option-block",
        "data-content-option-key": data._key,
        "data-content-option-name": data.name,
        "data-content-option": JSON.stringify(data),
        "data-content-options": JSON.stringify(groups),
        class: "WXE-content-option-mark",
        style: contentOptionMarkStyle(data.styles),
      }),
      0,
    ];
  },

  addCommands() {
    const createMark = (groups: ContentOptionBlockData[]) => {
      const normalizedGroups = mergeContentOptionGroups(groups);
      return this.type.create({
        ...normalizedGroups[0],
        groups: normalizedGroups,
      });
    };

    const collectInlineSegments = (state: any, from: number, to: number, nextGroup?: ContentOptionBlockData) => {
      const segments: Array<{ from: number; to: number; groups: ContentOptionBlockData[] }> = [];
      state.doc.nodesBetween(from, to, (node: any, pos: number) => {
        if (!isContentOptionInlineNode(node)) return;

        const nodeRange = getInlineNodeRange(node, pos);
        const segFrom = Math.max(from, nodeRange.start);
        const segTo = Math.min(to, nodeRange.end);
        if (segTo <= segFrom) return;

        const existingGroups = getNodeContentOptionGroups(node, this.type);
        const groups = nextGroup
          ? mergeContentOptionGroups(existingGroups, [nextGroup])
          : mergeContentOptionGroups(existingGroups);
        if (groups.length) segments.push({ from: segFrom, to: segTo, groups });
      });
      return segments;
    };

    const replaceSegments = (
      tr: any,
      from: number,
      to: number,
      segments: Array<{ from: number; to: number; groups: ContentOptionBlockData[] }>,
    ) => {
      tr.removeMark(from, to, this.type);
      segments.forEach((segment) => {
        if (!segment.groups.length) return;
        tr.addMark(segment.from, segment.to, createMark(segment.groups));
      });
    };

    return {
      addContentOptionBlock:
        (options) =>
        ({ tr, state, dispatch }) => {
          const { from, to, empty } = state.selection;
          if (empty) return false;
          const group = normalizeContentOptionBlock(options);
          const segments = collectInlineSegments(state, from, to, group);
          if (dispatch) replaceSegments(tr, from, to, segments);
          return true;
        },
      insertContentOptionBlock:
        (options) =>
        ({ tr, state, dispatch }) => {
          const { from, to, empty } = state.selection;
          if (empty) return false;
          const group = normalizeContentOptionBlock(options);
          const segments = collectInlineSegments(state, from, to, group);
          if (dispatch) replaceSegments(tr, from, to, segments);
          return true;
        },
      updateContentOptionBlock:
        (options) =>
        ({ tr, state, dispatch }) => {
          const nextGroup = normalizeContentOptionBlock(options);
          let found = false;
          const segments: Array<{ from: number; to: number; groups: ContentOptionBlockData[] }> = [];

          state.doc.nodesBetween(0, state.doc.content.size, (node, pos) => {
            if (!isContentOptionInlineNode(node)) return;
            const groups = getNodeContentOptionGroups(node, this.type);
            if (!groups.some((group) => group._key === options._key)) return;

            const nodeRange = getInlineNodeRange(node, pos);
            found = true;
            segments.push({
              from: nodeRange.start,
              to: nodeRange.end,
              groups: mergeContentOptionGroups(
                groups.map((group) => (group._key === options._key ? nextGroup : group)),
              ),
            });
          });

          if (dispatch && segments.length) {
            segments.forEach((segment) => replaceSegments(tr, segment.from, segment.to, [segment]));
          }
          return found;
        },
      removeContentOptionBlock:
        (_key) =>
        ({ tr, state, dispatch }) => {
          let found = false;
          const segments: Array<{ from: number; to: number; groups: ContentOptionBlockData[] }> = [];

          state.doc.nodesBetween(0, state.doc.content.size, (node, pos) => {
            if (!isContentOptionInlineNode(node)) return;
            const groups = getNodeContentOptionGroups(node, this.type);
            if (!groups.some((group) => group._key === _key)) return;

            const nodeRange = getInlineNodeRange(node, pos);
            found = true;
            segments.push({
              from: nodeRange.start,
              to: nodeRange.end,
              groups: groups.filter((group) => group._key !== _key),
            });
          });

          if (dispatch && segments.length) {
            segments.forEach((segment) => replaceSegments(tr, segment.from, segment.to, [segment]));
          }
          return found;
        },
    };
  },

  addProseMirrorPlugins() {
    return [
      new Plugin({
        key: new PluginKey("contentOptionBlockDecoration"),
        props: {
          decorations: (state) => buildContentOptionDecorationSet(state.doc, this.type),
        },
      }),
    ];
  },
});

registerTransformer("contentOptionBlock", {
  toTiptap: (child) => ({
    type: "contentOptionBlock",
    attrs: {
      ...normalizeContentOptionBlock(child),
      groups: [normalizeContentOptionBlock(child)],
    },
  }),
  toPortableText: (mark) => getContentOptionGroups(mark.attrs || mark),
});
