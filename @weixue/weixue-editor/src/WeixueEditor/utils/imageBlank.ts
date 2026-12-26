export interface ImageBlankRegion {
  _type: "imageBlank";
  _key: string;
  id: string;
  order: number;
  x: number;
  y: number;
  width: number;
  height: number;
  answer: string;
  acceptedAnswers: string[];
}

const MIN_REGION_PERCENT = 0.5;

export function generateImageBlankKey(prefix = "ib"): string {
  return `${prefix}-${Math.random().toString(36).slice(2, 10)}`;
}

function clamp(value: unknown, minimum: number, maximum: number, fallback: number): number {
  const number = Number(value);
  if (!Number.isFinite(number)) return fallback;
  return Math.min(maximum, Math.max(minimum, number));
}

function normalizePercent(value: unknown, fallback: number): number {
  const number = Number(value);
  if (!Number.isFinite(number)) return fallback;
  // Early versions of the feature may provide normalized 0..1 coordinates.
  return number >= 0 && number <= 1 ? number * 100 : number;
}

export function normalizeImageBlankRegions(input: unknown): ImageBlankRegion[] {
  if (!Array.isArray(input)) return [];
  const regions = input.map((item: any, index) => {
    const order = Math.max(1, Math.round(Number(item?.order) || index + 1));
    const x = clamp(normalizePercent(item?.x, 0), 0, 100 - MIN_REGION_PERCENT, 0);
    const y = clamp(normalizePercent(item?.y, 0), 0, 100 - MIN_REGION_PERCENT, 0);
    const width = clamp(normalizePercent(item?.width, 8), MIN_REGION_PERCENT, 100 - x, 8);
    const height = clamp(normalizePercent(item?.height, 8), MIN_REGION_PERCENT, 100 - y, 8);
    const id = String(item?.id || item?._key || generateImageBlankKey());
    return {
      ...item,
      _type: "imageBlank" as const,
      _key: String(item?._key || id || generateImageBlankKey()),
      id,
      order,
      x,
      y,
      width,
      height,
      answer: String(item?.answer || ""),
      acceptedAnswers: Array.isArray(item?.acceptedAnswers)
        ? item.acceptedAnswers.map((answer: unknown) => String(answer)).filter(Boolean)
        : [],
    };
  });
  return regions.sort((left, right) => left.order - right.order);
}

export function nextImageBlankOrder(input: unknown): number {
  return normalizeImageBlankRegions(input).reduce((max, region) => Math.max(max, region.order), 0) + 1;
}

export function imageBlankAnswerLabel(region: Pick<ImageBlankRegion, "id" | "_key">): string {
  return String(region?.id || region?._key || "");
}
