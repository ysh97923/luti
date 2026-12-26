export type FormulaSubject = "math" | "physics" | "chem";

export type FormulaDisplayMode = "inline" | "block";

export interface LatexFormulaAttrs {
  _key?: string;
  latex: string;
  displayMode?: FormulaDisplayMode;
  subject?: FormulaSubject;
  title?: string;
  source?: "manual" | "template" | "ocr" | "ai";
  styles?: {
    fontSize?: number;
    color?: string;
    textAlign?: "left" | "center" | "right";
  };
}

export interface FormulaTemplateItem {
  name: string;
  latex: string;
}

export interface FormulaTemplateGroup {
  id: string;
  category: string;
  subject: "math" | "phy" | "chem";
  level: "primary" | "middle" | "high" | "uni";
  items: FormulaTemplateItem[];
}

export interface FormulaSymbolItem {
  display: string;
  command: string;
  type?: string;
  matrixCustomizable?: boolean;
  matrixType?: string;
}

export interface FormulaSymbolTab {
  id: string;
  label: string;
  icon?: string;
  groups: FormulaSymbolItem[][];
}
