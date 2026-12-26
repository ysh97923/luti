import { getFlowChartBlanks, type FlowChartBlank } from "./flowChart";

export function normalizeNormalBlankStartIndex(value: unknown): number {
  const parsed = Number(value);
  return Number.isFinite(parsed) && parsed > 0 ? Math.floor(parsed) : 0;
}

export function isNumberedNormalBlank(value: any): boolean {
  const type = value?._type || value?.type?.name || value?.type;
  const variant = value?.variant ?? value?.attrs?.variant;
  return type === "normalBlank" && variant !== "example";
}

export function getNumberedFlowChartBlanks(chartInput: any): FlowChartBlank[] {
  return getFlowChartBlanks(chartInput).filter(isNumberedNormalBlank);
}

export function countNumberedNormalBlankChildren(children: any[] | undefined): number {
  return (children || []).filter(isNumberedNormalBlank).length;
}

export function countNumberedNormalBlanksBeforePosition(doc: any, position: number): number {
  if (!doc || typeof doc.nodesBetween !== "function" || !Number.isFinite(position)) return 0;

  const maxPosition = Number(doc.content?.size);
  const safePosition = Math.max(
    0,
    Number.isFinite(maxPosition) ? Math.min(position, maxPosition) : position,
  );
  let count = 0;

  doc.nodesBetween(0, safePosition, (node: any) => {
    if (node?.type?.name === "normalBlank" && node.attrs?.variant !== "example") {
      count += 1;
    } else if (node?.type?.name === "flowChart" && node.attrs?.chart) {
      count += getNumberedFlowChartBlanks(node.attrs.chart).length;
    }
  });

  return count;
}

export function countPortableTextNumberedNormalBlanks(value: any): number {
  if (!value) return 0;
  if (Array.isArray(value)) {
    return value.reduce(
      (count, item) => count + countPortableTextNumberedNormalBlanks(item),
      0,
    );
  }
  if (typeof value !== "object") return 0;
  if (isNumberedNormalBlank(value)) return 1;
  if (value._type === "normalBlank") return 0;
  if (value._type === "flowChart") return getNumberedFlowChartBlanks(value).length;

  return ["children", "content", "columns", "rows", "cells"].reduce(
    (count, key) => count + countPortableTextNumberedNormalBlanks(value[key]),
    0,
  );
}
