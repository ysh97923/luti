export const DEFAULT_TWO_COLUMN_LAYOUT = [25, 75];

export function getDefaultColumnsLayout(columnCount = 2): number[] {
  const count = Math.max(1, Math.floor(Number(columnCount) || 2));

  if (count === 2) {
    return [...DEFAULT_TWO_COLUMN_LAYOUT];
  }

  const base = Number((100 / count).toFixed(6));
  const layout = Array.from({ length: count }, () => base);
  layout[count - 1] = Number((100 - base * (count - 1)).toFixed(6));
  return layout;
}

export function parseColumnsLayout(value: unknown, columnCount = 2): number[] {
  if (Array.isArray(value)) {
    const layout = value.map(Number).filter((width) => Number.isFinite(width) && width > 0);
    return layout.length >= columnCount ? layout : getDefaultColumnsLayout(columnCount);
  }

  if (typeof value === "string" && value.trim()) {
    try {
      return parseColumnsLayout(JSON.parse(value), columnCount);
    } catch (error) {
      return parseColumnsLayout(value.split(","), columnCount);
    }
  }

  return getDefaultColumnsLayout(columnCount);
}
