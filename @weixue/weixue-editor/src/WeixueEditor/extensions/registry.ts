/**
 * 这个 `registry.ts` 文件是你之前设想的**“按需异步加载插件”**方案，但在目前的 `NewEditor.vue` 架构中，由于采用了 `import * as BusinessExtensions` 的同步聚合模式，这个文件确实**暂时没用上**。
 *
 * 不过，它是实现“100 个工具”不卡顿的**终极方案**。我们可以分析一下为什么它现在处于“闲置”状态，以及是否需要激活它。
 *
 * ---
 *
 * ### 1. 为什么现在没用上？
 *
 * 在当前的 `index.ts` 中，我们使用的是以下逻辑：
 *
 * ```typescript
 * import * as BusinessExtensions from './extensions/types';
 * // 👆 这一行会一次性把所有业务插件的代码全部加载进来
 *
 * ```
 *
 * 这种方式对于 10-20 个工具来说非常方便，因为逻辑简单。但正如你所担心的，如果以后有 100 个工具，即使只用了 3 个，浏览器也会一次性下载并运行所有 100 个插件的 JS，这会导致初次加载变慢。
 *
 * ### 2. 这个 `registry.ts` 的价值
 *
 * 你写的这个 `registry.ts` 利用了 `import().then()`，它的意义在于：
 *
 * * **真正按需**：只有当 `enabledTools` 包含 `blank` 时，浏览器才会去下载 `blank.ts` 的代码。
 * * **分包加载**：能显著减少首屏 JS 体积。
 *
 * ### 3. 目前的冲突点
 *
 * 如果现在强行切换到这个 `registry.ts`，会遇到两个问题：
 *
 * 1. **异步初始化问题**：Tiptap 的 `new Editor()` 是同步执行的。如果插件是异步加载的，你需要先 `await getDynamicExtensions` 拿到插件列表，然后再 `new Editor`。
 * 2. **Transformer 注册时机**：目前的 `transformer.ts` 依赖于插件被 `import` 时自动执行 `registerTransformer`。如果插件不加载，转换器就不知道怎么处理数据。
 *
 * ---
 *
 * ### 🛠️ 建议：暂时保留，后期优化
 *
 * **我建议你先维持现状（使用同步 import），原因如下：**
 *
 * * **开发效率**：同步模式下，增加一个功能只需要在 `extensions/types/index.ts` 导出即可，调试非常方便。
 * * **数量规模**：目前你只有 `blank`, `insertSquare`, `highlight`, `paragraphMarker` 等几个工具，总体体积很小，异步加载带来的复杂性超过了它的收益。
 *
 * **什么时候该启用它？**
 * 当你发现 `NewEditor.vue` 加载变慢，或者业务插件增加到 30 个以上时，我们再把 `initEditor` 改成异步初始化模式：
 *
 * ```typescript
 * // 未来的 NewEditor.vue 伪代码
 * const initEditor = async () => {
 *   // 1. 先异步获取插件列表
 *   const extensions = await getDynamicExtensions(props.enabledTools);
 *
 *   // 2. 再创建编辑器
 *   editor.value = new Editor({
 *     extensions,
 *     content: ...,
 *     // ...
 *   });
 * };
 *
 * ```
 *
 * ### 总结
 *
 * 这个文件是你留下的**性能优化后手**。现在它可以先躺在文件夹里。
 *
 * **现在的当务之急是处理 `highlight` 的重复警告。** 你可以按照我上一条建议，在 `index.ts` 里把 `QuestionHighlight` 设为固定插件，并在动态过滤循环里把它剔除掉，这样报错就消失了。
 *
 * **需要我帮你把最新的 `index.ts` 代码整理一份，彻底解决那个 Duplicate 警告吗？**
 */

export const ExtensionRegistry = {
    // 使用动态 import，只有调用时才加载 JS 文件
    blank: () => import('./blank').then(m => m.Blank),
    square: () => import('./insertSquare').then(m => m.InsertSquare),
    // highlight: () => import('./highlight').then(m => m.QuestionHighlight),
    paragraphMarker: () => import('./paragraphMarker').then(m => m.ParagraphMarker),
    // ... 其他 100 个工具
};

export async function getDynamicExtensions(enabledTools: string[]) {
    const baseExtensions = [/* StarterKit 等基础插件 */];
    const dynamicPromises = enabledTools
        .filter(name => ExtensionRegistry[name])
        .map(name => ExtensionRegistry[name]());

    const extensions = await Promise.all(dynamicPromises);
    return [...baseExtensions, ...extensions];
}