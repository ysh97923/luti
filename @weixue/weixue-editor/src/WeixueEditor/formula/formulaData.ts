import * as rawFormula from "./formula";
import type { FormulaSymbolItem, FormulaSymbolTab, FormulaTemplateGroup } from "./types";

const raw = rawFormula as any;

function normalizeSymbol(item: any): FormulaSymbolItem | null {
  if (!item) return null;
  const display = String(item.display ?? item.command ?? "");
  const command = String(item.command ?? item.display ?? "");
  if (!display || !command) return null;
  return {
    display,
    command,
    type: item.type,
    matrixCustomizable: item.matrixCustomizable,
    matrixType: item.matrixType,
  };
}

function normalizeGroups(groups: any[] = []): FormulaSymbolItem[][] {
  return groups
    .map((group) => (Array.isArray(group) ? group : []))
    .map((group) => group.map(normalizeSymbol).filter(Boolean) as FormulaSymbolItem[])
    .filter((group) => group.length > 0);
}

function symbol(display: string, command = display, type = "op"): FormulaSymbolItem {
  return { display, command, type };
}

function latexLabel(label: string) {
  return `<span class="latex-symbol-label">${label}</span>`;
}

function htmlIcon(className: string) {
  return `<span class="${className}"></span>`;
}

function template(label: string, command: string, type = "template") {
  return symbol(latexLabel(label), command, type);
}

function matrixTemplate(className: string, command = "ACTION_OPEN_MATRIX_PANEL", matrixType = "none"): FormulaSymbolItem {
  return {
    display: htmlIcon(`matrix-symbol ${className}`),
    command,
    type: "matrix",
    matrixCustomizable: command === "ACTION_OPEN_MATRIX_PANEL",
    matrixType,
  };
}

const p = "\\placeholder{}";

const commonTemplateGroups: FormulaSymbolItem[][] = [
  [
    template("\\frac{□}{□}", `\\frac{${p}}{${p}}`, "template"),
    template("\\sum_{□}^{□}", `\\sum_{${p}}^{${p}}`, "template"),
    template("\\int_{□}^{□}", `\\int_{${p}}^{${p}}`, "template"),
  ],
  [
    template("\\frac{□}{□}", `\\frac{${p}}{${p}}`, "set"),
    symbol(htmlIcon("slash-fraction-symbol"), `{}^{${p}}\\!/{ }_{${p}}`, "set"),
    template("\\sqrt{□}", `\\sqrt{${p}}`, "set"),
  ],
  [
    template("□^{□}", `^{${p}}`, "script"),
    template("□_{□}", `_{${p}}`, "script"),
  ],
  [
    template("(□)", `\\left(${p}\\right)`, "script"),
    template("\\left[□\\right]", `\\left[${p}\\right]`, "script"),
    template("\\{□\\}", `\\left\\{${p}\\right\\}`, "script"),
  ],
  [
    symbol("+", "+", "op"),
    symbol("/", "/", "op"),
    symbol("×", "\\times", "op"),
    symbol("±", "\\pm", "op"),
    symbol("−", "-", "op"),
    symbol("÷", "\\div", "op"),
  ],
  [
    symbol("≤", "\\leq", "rel"),
    symbol("∪", "\\cup", "set"),
    symbol("∈", "\\in", "set"),
    symbol("∩", "\\cap", "set"),
    symbol("≰", "\\nleqslant", "rel"),
    symbol("⊂", "\\subset", "set"),
  ],
  [
    symbol("π", "\\pi", "const"),
    symbol("φ", "\\varphi", "const"),
    symbol("∞", "\\infty", "const"),
    symbol("θ", "\\theta", "const"),
    symbol("α", "\\alpha", "const"),
    symbol("β", "\\beta", "const"),
  ],
  [
    symbol(htmlIcon("cancel-symbol cancel-up"), `\\cancel{${p}}`, "template"),
    symbol(htmlIcon("cancel-symbol cancel-down"), `\\bcancel{${p}}`, "template"),
  ],
];

const matrixSymbols: FormulaSymbolItem[][] = [
  [
    matrixTemplate("matrix-plain", "ACTION_OPEN_MATRIX_PANEL", "none"),
    matrixTemplate("matrix-bracket", "ACTION_OPEN_MATRIX_PANEL", "bracket"),
    matrixTemplate("matrix-paren", "ACTION_OPEN_MATRIX_PANEL", "paren"),
  ],
  [
    matrixTemplate("matrix-brace", "ACTION_OPEN_MATRIX_PANEL", "curly"),
    matrixTemplate("matrix-vmatrix", "ACTION_OPEN_MATRIX_PANEL", "vmatrix"),
    matrixTemplate("matrix-identity", "ACTION_OPEN_MATRIX_PANEL", "bracket-identity"),
  ],
  [
    matrixTemplate("matrix-grid-4", `\\begin{matrix}${p}&${p}\\\\${p}&${p}\\end{matrix}`),
    matrixTemplate("matrix-grid-bracket", `\\begin{bmatrix}${p}&${p}\\\\${p}&${p}\\end{bmatrix}`),
    matrixTemplate("matrix-grid-paren", `\\begin{pmatrix}${p}&${p}\\\\${p}&${p}\\end{pmatrix}`),
  ],
  [
    matrixTemplate("matrix-column", `\\begin{matrix}${p}\\\\${p}\\end{matrix}`),
    matrixTemplate("matrix-column-bracket", `\\begin{bmatrix}${p}\\\\${p}\\end{bmatrix}`),
    matrixTemplate("matrix-column-paren", `\\begin{pmatrix}${p}\\\\${p}\\end{pmatrix}`),
  ],
  [
    symbol("•••", "\\cdots", "matrix"),
    symbol("⋱", "\\ddots", "matrix"),
    symbol("⋮", "\\vdots", "matrix"),
  ],
];

const enhancedTemplateGroups: FormulaTemplateGroup[] = [
  {
    id: "math_primary_unit_conversion",
    category: "常用单位换算",
    subject: "math",
    level: "primary",
    items: [
      { name: "面积单位换算", latex: "1\\,\\mathrm{km}^{2} = 1\\,000\\,000\\,\\mathrm{m}^{2}" },
      { name: "人民币单位换算", latex: "1\\,\\text{元} = 10\\,\\text{角} = 100\\,\\text{分}" },
      { name: "时间单位换算", latex: "1\\,\\text{小时} = 60\\,\\text{分钟}" },
      { name: "体积单位换算", latex: "1\\,\\mathrm{m}^{3} = 1000\\,\\mathrm{L}" },
      { name: "长度单位换算", latex: "1\\,\\mathrm{km} = 1000\\,\\mathrm{m}" },
      { name: "重量单位换算", latex: "1\\,\\mathrm{kg} = 1000\\,\\mathrm{g}" },
      { name: "容积单位换算", latex: "1\\,\\mathrm{L} = 1000\\,\\mathrm{mL}" },
      { name: "分数与小数", latex: "\\frac{1}{2}=0.5,\\quad \\frac{1}{4}=0.25" },
      { name: "百分数换算", latex: "50\\% = \\frac{50}{100} = 0.5" },
      { name: "速度单位换算", latex: "1\\,\\mathrm{m/s} = 3.6\\,\\mathrm{km/h}" },
    ],
  },
  {
    id: "math_primary_application",
    category: "小学应用题",
    subject: "math",
    level: "primary",
    items: [
      { name: "单价数量总价", latex: "\\text{总价}=\\text{单价}\\times\\text{数量}" },
      { name: "速度时间路程", latex: "s = vt" },
      { name: "工作效率公式", latex: "\\text{工作总量}=\\text{工作效率}\\times\\text{工作时间}" },
      { name: "平均数", latex: "\\bar{x}=\\frac{x_1+x_2+\\cdots+x_n}{n}" },
      { name: "比例尺", latex: "\\text{比例尺}=\\frac{\\text{图上距离}}{\\text{实际距离}}" },
      { name: "折扣", latex: "\\text{现价}=\\text{原价}\\times\\text{折扣}" },
    ],
  },
  {
    id: "math_middle_geometry_more",
    category: "初中几何常用",
    subject: "math",
    level: "middle",
    items: [
      { name: "相似三角形", latex: "\\triangle ABC \\sim \\triangle A'B'C' \\Rightarrow \\frac{AB}{A'B'}=\\frac{BC}{B'C'}=\\frac{CA}{C'A'}" },
      { name: "三角形内角和", latex: "\\angle A + \\angle B + \\angle C = 180^{\\circ}" },
      { name: "圆周角定理", latex: "\\angle ACB = \\frac{1}{2}\\angle AOB" },
      { name: "切线长定理", latex: "PA = PB" },
      { name: "坐标距离公式", latex: "d=\\sqrt{(x_2-x_1)^2+(y_2-y_1)^2}" },
      { name: "中点坐标", latex: "M\\left(\\frac{x_1+x_2}{2},\\frac{y_1+y_2}{2}\\right)" },
    ],
  },
  {
    id: "math_high_derivative_common",
    category: "高中导数与函数",
    subject: "math",
    level: "high",
    items: [
      { name: "幂函数导数", latex: "(x^n)' = nx^{n-1}" },
      { name: "指数函数导数", latex: "(e^x)' = e^x" },
      { name: "对数函数导数", latex: "(\\ln x)' = \\frac{1}{x}" },
      { name: "正弦导数", latex: "(\\sin x)' = \\cos x" },
      { name: "余弦导数", latex: "(\\cos x)' = -\\sin x" },
      { name: "切线方程", latex: "y-y_0=f'(x_0)(x-x_0)" },
    ],
  },
  {
    id: "phy_motion_common",
    category: "运动学常用公式",
    subject: "phy",
    level: "high",
    items: [
      { name: "平均速度", latex: "\\bar{v}=\\frac{s}{t}" },
      { name: "加速度", latex: "a=\\frac{\\Delta v}{\\Delta t}" },
      { name: "速度时间关系", latex: "v=v_0+at" },
      { name: "位移时间关系", latex: "x=x_0+v_0t+\\frac{1}{2}at^2" },
      { name: "速度位移关系", latex: "v^2-v_0^2=2ax" },
      { name: "向心力", latex: "F_n=m\\frac{v^2}{r}=m\\omega^2r" },
      { name: "动量", latex: "p=mv" },
      { name: "冲量定理", latex: "I=Ft=\\Delta p" },
    ],
  },
  {
    id: "phy_electricity_common",
    category: "电学常用公式",
    subject: "phy",
    level: "high",
    items: [
      { name: "电功", latex: "W=UIt" },
      { name: "电功率", latex: "P=UI=I^2R=\\frac{U^2}{R}" },
      { name: "串联电阻", latex: "R=R_1+R_2+\\cdots+R_n" },
      { name: "并联电阻", latex: "\\frac{1}{R}=\\frac{1}{R_1}+\\frac{1}{R_2}+\\cdots+\\frac{1}{R_n}" },
      { name: "电容定义", latex: "C=\\frac{Q}{U}" },
      { name: "磁通量", latex: "\\Phi=BS\\cos\\theta" },
      { name: "感应电动势", latex: "\\mathcal{E}=-\\frac{\\Delta\\Phi}{\\Delta t}" },
    ],
  },
  {
    id: "phy_optics_waves",
    category: "光学与波动",
    subject: "phy",
    level: "high",
    items: [
      { name: "波速公式", latex: "v=f\\lambda" },
      { name: "折射定律", latex: "n_1\\sin i=n_2\\sin r" },
      { name: "薄透镜公式", latex: "\\frac{1}{f}=\\frac{1}{u}+\\frac{1}{v}" },
      { name: "放大率", latex: "m=\\frac{v}{u}" },
      { name: "光子能量", latex: "E=h\\nu=\\frac{hc}{\\lambda}" },
    ],
  },
  {
    id: "chem_equations_more",
    category: "常见化学反应",
    subject: "chem",
    level: "high",
    items: [
      { name: "铁与硫酸铜溶液反应", latex: "\\ce{Fe + CuSO4 -> FeSO4 + Cu}" },
      { name: "铝与氧气反应", latex: "\\ce{4Al + 3O2 -> 2Al2O3}" },
      { name: "锌和稀硫酸反应", latex: "\\ce{Zn + H2SO4 -> ZnSO4 + H2 ^}" },
      { name: "氯化铵与氢氧化钙反应", latex: "\\ce{2NH4Cl + Ca(OH)2 -> CaCl2 + 2NH3 ^ + 2H2O}" },
      { name: "水在通电条件下分解", latex: "\\ce{2H2O ->[\\text{电解}] 2H2 ^ + O2 ^}" },
      { name: "二氧化碳与水反应", latex: "\\ce{CO2 + H2O -> H2CO3}" },
      { name: "二氧化碳与澄清石灰水", latex: "\\ce{CO2 + Ca(OH)2 -> CaCO3 v + H2O}" },
      { name: "高锰酸钾制氧气", latex: "\\ce{2KMnO4 ->[\\Delta] K2MnO4 + MnO2 + O2 ^}" },
    ],
  },
  {
    id: "chem_experiment_reagents",
    category: "化学实验试剂",
    subject: "chem",
    level: "high",
    items: [
      { name: "亚铁离子与硫氰酸钾", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{FeCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{KCNS}(\\mathrm{aq})" },
      { name: "铁离子与硫氰酸钾", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{FeCl}_{3}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{KCNS}(\\mathrm{aq})" },
      { name: "氯化铜与氨水", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{CuCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{NH}_{3}(\\mathrm{aq})" },
      { name: "氯化锌与氨水", latex: "50\\,\\mathrm{cm}^{3}\\text{ 的 }0.1\\,\\mathrm{M}\\,\\mathrm{ZnCl}_{2}(\\mathrm{aq})+50\\,\\mathrm{cm}^{3}\\text{ 的 }1\\,\\mathrm{M}\\,\\mathrm{NH}_{3}(\\mathrm{aq})" },
      { name: "铁离子检验", latex: "\\ce{Fe^{3+} + SCN- <=> [FeSCN]^{2+}}" },
      { name: "铜氨络合离子", latex: "\\ce{Cu^{2+} + 4NH3 <=> [Cu(NH3)4]^{2+}}" },
      { name: "锌氨络合离子", latex: "\\ce{Zn^{2+} + 4NH3 <=> [Zn(NH3)4]^{2+}}" },
    ],
  },
  {
    id: "chem_ionic_equations",
    category: "离子方程式",
    subject: "chem",
    level: "high",
    items: [
      { name: "酸碱中和", latex: "\\ce{H+ + OH- -> H2O}" },
      { name: "碳酸钙与盐酸", latex: "\\ce{CaCO3 + 2H+ -> Ca^{2+} + CO2 ^ + H2O}" },
      { name: "硫酸根检验", latex: "\\ce{Ba^{2+} + SO4^{2-} -> BaSO4 v}" },
      { name: "氯离子检验", latex: "\\ce{Ag+ + Cl- -> AgCl v}" },
      { name: "铁置换铜", latex: "\\ce{Fe + Cu^{2+} -> Fe^{2+} + Cu}" },
      { name: "铝离子与氢氧根", latex: "\\ce{Al^{3+} + 3OH- -> Al(OH)3 v}" },
    ],
  },
];

function mergeTemplateGroups(groups: FormulaTemplateGroup[]): FormulaTemplateGroup[] {
  const seen = new Set<string>();
  return groups.filter((group) => {
    const key = group.id;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

export const FORMULA_TEMPLATE_GROUPS: FormulaTemplateGroup[] = mergeTemplateGroups([
  ...enhancedTemplateGroups,
  ...((raw.n || []) as FormulaTemplateGroup[]),
]);

const superscriptAndSubscriptGroups: FormulaSymbolItem[][] = [
  [
    template("□^{□}", `^{${p}}`, "script"),
    template("□_{□}", `_{${p}}`, "script"),
    template("□^{□}_{□}", `^{${p}}_{${p}}`, "script"),
    template("\\overline{□}", `\\overline{${p}}`, "script"),
    template("\\underline{□}", `\\underline{${p}}`, "script"),
    template("\\vec{□}", `\\vec{${p}}`, "script"),
    template("\\hat{□}", `\\hat{${p}}`, "script"),
    template("\\bar{□}", `\\bar{${p}}`, "script"),
    template("\\dot{□}", `\\dot{${p}}`, "script"),
  ],
  [
    template("\\ddot{□}", `\\ddot{${p}}`, "script"),
    template("\\tilde{□}", `\\tilde{${p}}`, "script"),
    template("\\overbrace{□}", `\\overbrace{${p}}`, "script"),
    template("\\underbrace{□}", `\\underbrace{${p}}`, "script"),
    template("\\overrightarrow{□}", `\\overrightarrow{${p}}`, "script"),
    template("\\overleftarrow{□}", `\\overleftarrow{${p}}`, "script"),
    template("\\overleftrightarrow{□}", `\\overleftrightarrow{${p}}`, "script"),
    template("\\underrightarrow{□}", `\\underrightarrow{${p}}`, "script"),
    template("\\underleftarrow{□}", `\\underleftarrow{${p}}`, "script"),
  ],
  [
    template("\\overset{□}{→}", `\\overset{${p}}{\\to}`, "script"),
    template("\\underset{□}{←}", `\\underset{${p}}{\\leftarrow}`, "script"),
    template("\\xleftarrow{□}", `\\xleftarrow{${p}}`, "script"),
    template("\\xrightarrow{□}", `\\xrightarrow{${p}}`, "script"),
    template("\\xleftrightarrow{□}", `\\xleftrightarrow{${p}}`, "script"),
    template("\\stackrel{□}{=}", `\\stackrel{${p}}{=}`, "script"),
    template("\\underset{□}{=}", `\\underset{${p}}{=}`, "script"),
    template("□^{\\prime}", "^{\\prime}", "script"),
    template("□^{\\prime\\prime}", "^{\\prime\\prime}", "script"),
  ],
];

const largeOperatorGroups: FormulaSymbolItem[][] = [
  [
    template("\\sum_{□}^{□}", `\\sum_{${p}}^{${p}}`, "large"),
    template("\\prod_{□}^{□}", `\\prod_{${p}}^{${p}}`, "large"),
    template("\\coprod_{□}^{□}", `\\coprod_{${p}}^{${p}}`, "large"),
    template("\\bigcup_{□}^{□}", `\\bigcup_{${p}}^{${p}}`, "large"),
    template("\\bigcap_{□}^{□}", `\\bigcap_{${p}}^{${p}}`, "large"),
    template("\\bigvee_{□}^{□}", `\\bigvee_{${p}}^{${p}}`, "large"),
    template("\\bigwedge_{□}^{□}", `\\bigwedge_{${p}}^{${p}}`, "large"),
  ],
  [
    template("\\int_{□}^{□}", `\\int_{${p}}^{${p}}`, "large"),
    template("\\iint_{□}^{□}", `\\iint_{${p}}^{${p}}`, "large"),
    template("\\iiint_{□}^{□}", `\\iiint_{${p}}^{${p}}`, "large"),
    template("\\oint_{□}^{□}", `\\oint_{${p}}^{${p}}`, "large"),
    template("\\oiint_{□}^{□}", `\\oiint_{${p}}^{${p}}`, "large"),
    template("\\oiiint_{□}^{□}", `\\oiiint_{${p}}^{${p}}`, "large"),
  ],
  [
    template("\\sum", "\\sum", "op"),
    template("\\iiint", "\\iiint", "op"),
    template("\\bigcup", "\\bigcup", "op"),
    template("\\oint", "\\oint", "op"),
    template("\\bigwedge", "\\bigwedge", "op"),
    template("\\int", "\\int", "op"),
    template("\\prod", "\\prod", "op"),
    template("\\emptyset", "\\emptyset", "op"),
    template("\\bigvee", "\\bigvee", "op"),
  ],
  [
    template("\\lim_{□\\to□}", `\\lim_{${p} \\to ${p}}`, "large"),
    template("\\frac{d□}{d□}", `\\frac{d${p}}{d${p}}`, "large"),
    template("\\partial", "\\partial", "large"),
    template("\\lim_{□}", `\\lim_{${p}}`, "large"),
    template("\\frac{\\partial□}{\\partial□}", `\\frac{\\partial ${p}}{\\partial ${p}}`, "large"),
    template("d", "d", "op"),
  ],
  [
    template("\\nabla\\times□", `\\nabla\\times ${p}`, "large"),
    template("\\Delta□", `\\Delta ${p}`, "large"),
    template("\\nabla\\cdot□", `\\nabla\\cdot ${p}`, "large"),
    template("\\nabla□", `\\nabla ${p}`, "large"),
  ],
];

const functionGroups: FormulaSymbolItem[][] = [
  [
    symbol("ln(□)", "\\ln(\\placeholder{})", "func"),
    symbol("log(□)", "\\log(\\placeholder{})", "func"),
    symbol("logₐ(□)", "\\log_{\\placeholder{}}(\\placeholder{})", "func"),
    symbol("log(10,□)", "\\log(10,\\placeholder{})", "func"),
  ],
  [
    symbol("exp(□)", "\\exp(\\placeholder{})", "func"),
    symbol("sin(□)", "\\sin(\\placeholder{})", "func"),
    symbol("tan(□)", "\\tan(\\placeholder{})", "func"),
    symbol("sec(□)", "\\sec(\\placeholder{})", "func"),
  ],
  [
    symbol("cos(□)", "\\cos(\\placeholder{})", "func"),
    symbol("cot(□)", "\\cot(\\placeholder{})", "func"),
    symbol("csc(□)", "\\csc(\\placeholder{})", "func"),
  ],
  [
    symbol("sin⁻¹(□)", "\\sin^{-1}(\\placeholder{})", "func"),
    symbol("tan⁻¹(□)", "\\tan^{-1}(\\placeholder{})", "func"),
    symbol("sec⁻¹(□)", "\\sec^{-1}(\\placeholder{})", "func"),
  ],
  [
    symbol("cos⁻¹(□)", "\\cos^{-1}(\\placeholder{})", "func"),
    symbol("cot⁻¹(□)", "\\cot^{-1}(\\placeholder{})", "func"),
    symbol("csc⁻¹(□)", "\\csc^{-1}(\\placeholder{})", "func"),
  ],
  [
    symbol("arcsin(□)", "\\arcsin(\\placeholder{})", "func"),
    symbol("arctan(□)", "\\arctan(\\placeholder{})", "func"),
    symbol("arcsec(□)", "\\arcsec(\\placeholder{})", "func"),
  ],
  [
    symbol("arccos(□)", "\\arccos(\\placeholder{})", "func"),
    symbol("arccot(□)", "\\arccot(\\placeholder{})", "func"),
    symbol("arccsc(□)", "\\arccsc(\\placeholder{})", "func"),
  ],
  [
    symbol("min □", "\\min_{\\placeholder{}}", "func"),
    symbol("max □", "\\max_{\\placeholder{}}", "func"),
  ],
];

const hyperbolicFunctionGroups: FormulaSymbolItem[][] = [
  [
    symbol("sinh(□)", "\\sinh(\\placeholder{})", "func"),
    symbol("tanh(□)", "\\tanh(\\placeholder{})", "func"),
    symbol("sech(□)", "\\operatorname{sech}(\\placeholder{})", "func"),
  ],
  [
    symbol("csch(□)", "\\operatorname{csch}(\\placeholder{})", "func"),
    symbol("coth(□)", "\\coth(\\placeholder{})", "func"),
    symbol("cosh(□)", "\\cosh(\\placeholder{})", "func"),
  ],
  [
    symbol("sinh⁻¹(□)", "\\sinh^{-1}(\\placeholder{})", "func"),
    symbol("tanh⁻¹(□)", "\\tanh^{-1}(\\placeholder{})", "func"),
    symbol("sech⁻¹(□)", "\\operatorname{sech}^{-1}(\\placeholder{})", "func"),
  ],
  [
    symbol("cosh⁻¹(□)", "\\cosh^{-1}(\\placeholder{})", "func"),
    symbol("coth⁻¹(□)", "\\coth^{-1}(\\placeholder{})", "func"),
    symbol("csch⁻¹(□)", "\\operatorname{csch}^{-1}(\\placeholder{})", "func"),
  ],
  [
    symbol("arcsinh(□)", "\\operatorname{arcsinh}(\\placeholder{})", "func"),
    symbol("arctanh(□)", "\\operatorname{arctanh}(\\placeholder{})", "func"),
    symbol("arcsech(□)", "\\operatorname{arcsech}(\\placeholder{})", "func"),
  ],
  [
    symbol("arccosh(□)", "\\operatorname{arccosh}(\\placeholder{})", "func"),
    symbol("arccoth(□)", "\\operatorname{arccoth}(\\placeholder{})", "func"),
    symbol("arccsch(□)", "\\operatorname{arccsch}(\\placeholder{})", "func"),
  ],
];

const chemicalCommonGroups: FormulaSymbolItem[][] = [
  [
    symbol("←", "\\leftarrow", "arrow"),
    symbol("→", "\\rightarrow", "arrow"),
    symbol("↔", "\\leftrightarrow", "arrow"),
    symbol("⇄", "\\rightleftarrows", "arrow"),
    symbol("⇌", "\\rightleftharpoons", "arrow"),
    symbol("↓", "\\downarrow", "arrow"),
    symbol("↑", "\\uparrow", "arrow"),
    symbol("Δ", "\\Delta", "arrow"),
  ],
  [
    symbol("+", "+", "op"),
    symbol("-", "-", "op"),
    symbol("=", "=", "op"),
    symbol("±", "\\pm", "op"),
    symbol("≡", "\\equiv", "op"),
    symbol("—", "-", "op"),
    symbol("⋯", "\\cdots", "op"),
  ],
  [
    symbol("≡", "\\equiv", "bond"),
    symbol("══", "=", "bond"),
    symbol("⇢", "\\rightarrow", "bond"),
    symbol("⋯⋯", "\\cdots", "bond"),
    symbol("⋮", "\\vdots", "bond"),
  ],
  [
    symbol(latexLabel("^{227}_{90}\\mathrm{Th}^{+}"), "^{227}_{90}\\mathrm{Th}^{+}", "nuclear"),
    symbol(latexLabel("^{0}_{-1}\\mathrm{n}^{-}"), "^{0}_{-1}\\mathrm{n}^{-}", "nuclear"),
    symbol(latexLabel("\\mathrm{H}^{3}\\mathrm{PO}"), "\\mathrm{H}^{3}\\mathrm{PO}", "nuclear"),
  ],
];

export const FORMULA_MATH_SYMBOL_TABS: FormulaSymbolTab[] = [
  {
    id: "common",
    label: "常用",
    icon: "⊞",
    groups: commonTemplateGroups,
  },
  {
    id: "operators",
    label: "运算",
    icon: "⊞",
    groups: normalizeGroups(raw.o || []),
  },
  {
    id: "relations",
    label: "关系",
    icon: "↔",
    groups: normalizeGroups(raw.r || []),
  },
  {
    id: "arrows",
    label: "箭头",
    icon: "↔",
    groups: normalizeGroups(raw.l || []),
  },
  {
    id: "greek",
    label: "希腊",
    icon: "α",
    groups: normalizeGroups(raw.k || []),
  },
  {
    id: "matrix",
    label: "矩阵",
    icon: "▦",
    groups: matrixSymbols,
  },
  {
    id: "scripts",
    label: "上下标",
    icon: "x",
    groups: superscriptAndSubscriptGroups,
  },
  {
    id: "large",
    label: "大型运算",
    icon: "∑",
    groups: largeOperatorGroups,
  },
  {
    id: "functions",
    label: "函数",
    icon: "ƒ",
    groups: functionGroups,
  },
  {
    id: "trig",
    label: "sin双曲三角函数",
    icon: "ψ",
    groups: hyperbolicFunctionGroups,
  },
];

export const FORMULA_CHEM_SYMBOL_TABS: FormulaSymbolTab[] = [
  {
    id: "chem-substance",
    label: "化学物质",
    icon: "⊞",
    groups: normalizeGroups(raw.h || []),
  },
  {
    id: "chem-ion",
    label: "化学离子",
    icon: "⊞",
    groups: normalizeGroups(raw.f || []),
  },
  {
    id: "chem-common",
    label: "常用符号",
    icon: "↔",
    groups: chemicalCommonGroups,
  },
  {
    id: "chem-greek",
    label: "希腊字母",
    icon: "α",
    groups: normalizeGroups(raw.e || []),
  },
  {
    id: "chem-elements",
    label: "化学元素",
    icon: "↔",
    groups: normalizeGroups(raw.d || []),
  },
];

export const FORMULA_SYMBOL_TABS: FormulaSymbolTab[] = FORMULA_MATH_SYMBOL_TABS;

export const FORMULA_SUBJECTS = [
  { id: "math", label: "数学" },
  { id: "physics", label: "物理" },
  { id: "chem", label: "化学" },
] as const;

export const FORMULA_LEVELS = [
  { id: "primary", label: "小学数学" },
  { id: "middle", label: "初中数学" },
  { id: "high", label: "高中数学" },
  { id: "uni", label: "高等数学" },
] as const;
