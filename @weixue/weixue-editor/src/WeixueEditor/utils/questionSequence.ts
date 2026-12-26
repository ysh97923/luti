export const QUESTION_SEQUENCE_VARIANTS = [
  "range",
  "single",
  "paragraphSingle",
] as const;

export type QuestionSequenceVariant = (typeof QUESTION_SEQUENCE_VARIANTS)[number];

export interface QuestionSequenceSource {
  question_start?: string | number | null;
  question_end?: string | number | null;
  paragraph_question?: string | number | null;
}

export interface QuestionSequenceValues {
  start: string;
  end: string;
  paragraph: string;
}

export type QuestionSequenceLimitValue = number | null;

export interface QuestionSequenceLimitConfig {
  range?: QuestionSequenceLimitValue;
  single?: QuestionSequenceLimitValue;
  paragraphSingle?: QuestionSequenceLimitValue;
}

export type QuestionSequenceLimit =
  | QuestionSequenceLimitValue
  | QuestionSequenceLimitConfig;

export type QuestionSequenceCounts = Record<QuestionSequenceVariant, number>;

export const DEFAULT_QUESTION_SEQUENCE_LIMITS: Readonly<
  Required<QuestionSequenceLimitConfig>
> = {
  range: 1,
  single: 1,
  paragraphSingle: 1,
};

export function createQuestionSequenceCounts(): QuestionSequenceCounts {
  return {
    range: 0,
    single: 0,
    paragraphSingle: 0,
  };
}

function normalizeQuestionSequenceCount(value: unknown): number {
  return typeof value === "number" && Number.isFinite(value) && value > 0
    ? Math.floor(value)
    : 0;
}

function normalizeQuestionSequenceLimitValue(
  value: unknown,
  fallback: number,
): QuestionSequenceLimitValue {
  if (value === null) return null;
  if (typeof value !== "number") return fallback;
  if (!Number.isFinite(value) || value < 0) return null;
  return Math.floor(value);
}

export function getQuestionSequenceTotalCount(
  counts: Partial<QuestionSequenceCounts>,
): number {
  return QUESTION_SEQUENCE_VARIANTS.reduce(
    (total, variant) => total + normalizeQuestionSequenceCount(counts[variant]),
    0,
  );
}

export function canInsertQuestionSequenceVariant(
  variant: QuestionSequenceVariant,
  limit: QuestionSequenceLimit | undefined,
  counts: Partial<QuestionSequenceCounts>,
  totalCount?: number,
): boolean {
  if (typeof limit === "number" || limit === null) {
    const normalizedLimit = normalizeQuestionSequenceLimitValue(limit, 1);
    return normalizedLimit === null
      || normalizeQuestionSequenceCount(totalCount ?? getQuestionSequenceTotalCount(counts))
        < normalizedLimit;
  }

  const normalizedCounts: QuestionSequenceCounts = {
    range: normalizeQuestionSequenceCount(counts.range),
    single: normalizeQuestionSequenceCount(counts.single),
    paragraphSingle: normalizeQuestionSequenceCount(counts.paragraphSingle),
  };

  if (variant === "range" && normalizedCounts.single > 0) return false;
  if (variant === "single" && normalizedCounts.range > 0) return false;

  const normalizedLimit = normalizeQuestionSequenceLimitValue(
    limit?.[variant],
    DEFAULT_QUESTION_SEQUENCE_LIMITS[variant],
  );
  return normalizedLimit === null || normalizedCounts[variant] < normalizedLimit;
}

export function isQuestionSequenceVariant(
  value: unknown,
): value is QuestionSequenceVariant {
  return QUESTION_SEQUENCE_VARIANTS.includes(value as QuestionSequenceVariant);
}

export function normalizeQuestionSequenceVariant(
  value: unknown,
): QuestionSequenceVariant {
  return isQuestionSequenceVariant(value) ? value : "single";
}

export function normalizeQuestionSequenceValue(value: unknown): string {
  return String(value ?? "").replace(/\D/g, "");
}

export function normalizeQuestionSequenceSource(
  source?: QuestionSequenceSource | null,
): QuestionSequenceValues {
  return {
    start: normalizeQuestionSequenceValue(source?.question_start),
    end: normalizeQuestionSequenceValue(source?.question_end),
    paragraph: normalizeQuestionSequenceValue(source?.paragraph_question),
  };
}

export function getQuestionSequenceLabel(
  variant: unknown,
  source?: QuestionSequenceSource | null,
): string {
  const normalizedVariant = normalizeQuestionSequenceVariant(variant);
  const { start, end, paragraph } = normalizeQuestionSequenceSource(source);

  if (normalizedVariant === "range") return `${start}-${end}`;
  if (normalizedVariant === "paragraphSingle") return paragraph;
  return start;
}
