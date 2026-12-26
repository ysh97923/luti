import "mathlive/static.css";
import "mathlive/fonts.css";

export type MathfieldElementLike = HTMLElement & {
  value: string;
  insert?: (latex: string, options?: Record<string, unknown>) => void;
  executeCommand?: (command: string | [string, ...unknown[]]) => void;
  setOptions?: (options: Record<string, unknown>) => void;
};

let mathLivePromise: Promise<void> | null = null;

export function ensureMathLive(): Promise<void> {
  if (typeof window === "undefined" || typeof customElements === "undefined") {
    return Promise.resolve();
  }

  if (customElements.get("math-field")) {
    return Promise.resolve();
  }

  if (!mathLivePromise) {
    mathLivePromise = import("mathlive").then(() =>
      customElements.whenDefined("math-field").then(() => undefined),
    );
  }

  return mathLivePromise;
}
