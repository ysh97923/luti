import { createApp, h, ref } from "vue";
import LatexFormulaDialog from "./LatexFormulaDialog.vue";
import type { FormulaDisplayMode, FormulaSubject, LatexFormulaAttrs } from "../../formula/types";

export interface OpenLatexFormulaDialogOptions {
  /** 初始 LaTeX 表达式或完整属性对象 */
  initialValue?: Partial<LatexFormulaAttrs> | string;
  /** LaTeX 表达式字符串快捷传入 */
  latex?: string;
  /** 显示模式：行内公式或独立块级公式 */
  displayMode?: FormulaDisplayMode;
  /** 学科模式：数学、物理、化学 */
  subject?: FormulaSubject;
  /** 弹窗标题，默认 'LaTeX' */
  dialogTitle?: string;
  /** 弹窗副标题，默认 '多学科公式编辑 | 威学一百' */
  dialogSubtitle?: string;
  /** 是否允许保存空内容，默认 false */
  allowEmpty?: boolean;
}

/**
 * 以函数式/命令式的方式打开公式编辑弹窗。
 * 用户点击确定后返回 LatexFormulaAttrs 对象；点击取消或关闭后返回 null。
 */
export function openLatexFormulaDialog(
  options: OpenLatexFormulaDialogOptions = {},
): Promise<LatexFormulaAttrs | null> {
  return new Promise((resolve) => {
    if (typeof document === "undefined") {
      resolve(null);
      return;
    }

    const container = document.createElement("div");
    container.className = "wxe-latex-dialog-mount-node";
    document.body.appendChild(container);

    const visible = ref(true);

    const cleanup = () => {
      visible.value = false;
      setTimeout(() => {
        try {
          app.unmount();
          container.remove();
        } catch {
          // ignore
        }
      }, 100);
    };

    const handleConfirm = (value: LatexFormulaAttrs) => {
      cleanup();
      resolve(value);
    };

    const handleCancel = () => {
      cleanup();
      resolve(null);
    };

    const app = createApp({
      setup() {
        return () =>
          h(LatexFormulaDialog, {
            visible: visible.value,
            "onUpdate:visible": (val: boolean) => {
              visible.value = val;
              if (!val) {
                cleanup();
                resolve(null);
              }
            },
            modelValue: options.initialValue ?? options.latex,
            displayMode: options.displayMode,
            subject: options.subject,
            dialogTitle: options.dialogTitle,
            dialogSubtitle: options.dialogSubtitle,
            allowEmpty: options.allowEmpty,
            onConfirm: handleConfirm,
            onCancel: handleCancel,
          });
      },
    });

    app.mount(container);
  });
}
