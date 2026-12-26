import type { PortableTextContent, PortableTextTextBlock } from "./types";

export type PortableTextContentInput =
  | PortableTextContent
  | string
  | null
  | undefined;

export function createPortableTextKey(): string {
  return Math.random().toString(36).substring(2, 10);
}

function createTextBlock(text: string): PortableTextTextBlock {
  return {
    _key: createPortableTextKey(),
    _type: "block",
    style: "normal",
    children: [
      {
        _key: createPortableTextKey(),
        _type: "span",
        text,
        marks: [],
      },
    ],
    markDefs: [],
  };
}

export function normalizePortableTextContent(
  value: PortableTextContentInput,
): PortableTextContent {
  if (Array.isArray(value)) return value;
  if (value == null) return [];

  if (typeof value === "string") {
    const trimmedValue = value.trim();
    if (!trimmedValue) return [];

    try {
      const parsedValue = JSON.parse(trimmedValue);
      if (Array.isArray(parsedValue)) return parsedValue;
    } catch {
      // 普通旧字符串不是 JSON，按纯文本兼容。
    }

    return value.split(/\r?\n/).map((line) => createTextBlock(line));
  }

  return [];
}

export function isPortableTextStringInput(
  value: PortableTextContentInput,
): value is string {
  return typeof value === "string";
}
