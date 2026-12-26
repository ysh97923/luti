export function escapeHtml(value: unknown): string {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

export function escapeAttr(value: unknown): string {
  return escapeHtml(value).replace(/`/g, "&#96;");
}

const SAFE_URL_PROTOCOLS = new Set(["http:", "https:", "mailto:", "tel:"]);

export function sanitizeUrl(value: unknown): string {
  const source = String(value ?? "").trim();
  if (!source) return "";
  if (source.startsWith("/") || source.startsWith("#") || source.startsWith("./") || source.startsWith("../")) {
    return escapeAttr(source);
  }

  try {
    const parsed = new URL(source, "https://weixue.invalid");
    return SAFE_URL_PROTOCOLS.has(parsed.protocol) ? escapeAttr(source) : "";
  } catch {
    return "";
  }
}

