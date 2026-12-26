export function envString(name: string, fallback = ""): string {
  return process.env[name]?.trim() || fallback;
}

export function envInteger(name: string, fallback: number, minimum = 1): number {
  const rawValue = process.env[name]?.trim();
  if (!rawValue) return fallback;

  const value = Number(rawValue);
  if (!Number.isSafeInteger(value) || value < minimum) {
    throw new Error(`${name} must be an integer greater than or equal to ${minimum}`);
  }
  return value;
}

export function envBoolean(name: string, fallback: boolean): boolean {
  const rawValue = process.env[name]?.trim().toLowerCase();
  if (!rawValue) return fallback;
  if (["1", "true", "yes", "on"].includes(rawValue)) return true;
  if (["0", "false", "no", "off"].includes(rawValue)) return false;
  throw new Error(`${name} must be true or false`);
}

export function envList(name: string, fallback: string[] = []): string[] {
  const rawValue = process.env[name]?.trim();
  if (!rawValue) return fallback;
  return rawValue
    .split(",")
    .map((value) => value.trim())
    .filter(Boolean);
}
