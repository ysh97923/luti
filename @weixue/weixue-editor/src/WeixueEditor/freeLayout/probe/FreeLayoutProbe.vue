<script setup lang="ts">
import { computed, nextTick, onMounted, onBeforeUnmount, ref } from 'vue';
import { WeixueEditor, tiptapToPortableText, portableTextToTiptap } from '../../../weixue-editor';
import { WeixueRenderVue, WeixueRenderHtml, getEditorOriginContent } from '../../../render';
import { freeLayoutKey } from '../editorLayout';
import { createFreeLayoutFixture } from './fixture';
import { mountReadOnlyLayout } from '../readOnlyLayout';
import { mountFreeLayout } from '../html';
import { changeStructure } from './structureCases';
import { runPasteCases, copyContainerAndPaste, copyPartialAndPaste } from './pasteCases';
import { createIntegrationHarness, runUploadCases } from './integrationCases';
import { runProtocolCases } from './protocolCases';

let toolbarContext: any;
const captureToolbar = (toolbar: any) => { toolbarContext = toolbar; return true; };
const model = ref(createFreeLayoutFixture());
const editorRef = ref<any>(null);
const instanceKey = ref(0);
const width = ref(800);
const errors = ref<string[]>([]);
const renderModel = ref<any[] | null>(null);
const renderWidth = ref(758);
const htmlRoot = ref<HTMLElement>();
let enhancedHTML: ReturnType<typeof mountReadOnlyLayout> | undefined;
const html = computed(() => renderModel.value ? WeixueRenderHtml(renderModel.value) : '');
const getEditor = () => editorRef.value?.getEditor();
const snapshot = () => tiptapToPortableText(getEditor().getJSON());
const move = (x: number) => {
  const editor = getEditor();
  editor?.state.doc.descendants((node, pos) => {
    if (node.type.name !== 'freeLayoutImage') return;
    editor.view.dispatch(editor.state.tr.setNodeMarkup(pos, undefined, { ...node.attrs, placement: { ...node.attrs.placement, xRatio: x } }));
    return false;
  });
};
const reset = () => { model.value = createFreeLayoutFixture(); instanceKey.value++; };
const reload = () => { model.value = snapshot(); instanceKey.value++; };
const renderViews = async () => {
  enhancedHTML?.destroy();
  enhancedHTML = undefined;
  renderModel.value = snapshot();
  renderWidth.value = getEditor().view.dom.querySelector('[data-free-layout-container]').clientWidth;
  await nextTick();
  const root = htmlRoot.value!.querySelector('[data-free-layout-container]') as HTMLElement;
  enhancedHTML = mountReadOnlyLayout(root, renderModel.value[0]);
};

onMounted(() => {
  // 仅验证页公开诊断句柄，普通编辑器及库入口不暴露此全局对象。
  (window as any).__freeLayoutProbe = {
    createIntegrationHarness, runUploadCases,
    getToolbar: () => toolbarContext,
    getEditor, snapshot, move, reset, reload, runProtocolCases,
    renderViews,
    mountHTML: mountFreeLayout,
    changeStructure: (operation: string) => changeStructure(getEditor(),operation),
    partialPaste: (kind: any, native: boolean, outside: boolean) => copyPartialAndPaste(getEditor(),kind,native,outside),
    pasteCases: () => runPasteCases(getEditor()),
    copyContainerAndPaste: () => copyContainerAndPaste(getEditor()),
    baseHTML: () => WeixueRenderHtml(snapshot()),
    renders: () => ({
      vue: (document.querySelector('[data-probe-render="vue"] [data-free-layout-container]') as any)?.__probeLayout?.(),
      html: enhancedHTML?.snapshot(),
    }),
    origin: () => getEditorOriginContent(snapshot()),
    layout: () => {
      const state = getEditor()?.state;
      const value = state && freeLayoutKey.getState(state);
      return value && { paragraphs: value.paragraphs, images: value.images, duration: value.duration, revision: value.revision, error: value.error };
    },
    roundtrip: () => tiptapToPortableText(portableTextToTiptap(snapshot())),
    errors: () => [...errors.value],
  };
});
onBeforeUnmount(() => { enhancedHTML?.destroy(); delete (window as any).__freeLayoutProbe; });
</script>

<template>
  <main class="free-layout-probe-page">
    <h1>自由布局 · 图文编辑</h1>
    <p>图片可自由拖动、等比缩放，并随关联段落移动；文字在图片两侧连续排布。</p>
    <div class="probe-controls">
      <button @click="move(0)">图片靠左</button>
      <button @click="move(0.35)">图片居中</button>
      <button @click="move(0.7)">图片靠右</button>
      <button @click="reload">保存并重新加载</button>
      <button @click="reset">重置样例</button>
      <button @click="renderViews">对比只读渲染</button>
      <label>内容宽度 <input v-model.number="width" type="range" min="500" max="1000"> {{ width }}px</label>
    </div>
    <div :style="{ width: width + 'px', maxWidth: '100%' }">
      <WeixueEditor :key="instanceKey" ref="editorRef" v-model="model"
        :enabled-tools="['freeLayout', 'normalBlank', 'latexFormula']" :model-update-delay="0"
        @plugin-error="error => errors.push(error.message)">
        <template #toolbar-append="toolbar"><span v-if="captureToolbar(toolbar)" hidden /></template>
      </WeixueEditor>
    </div>
    <pre v-if="errors.length" role="alert">{{ errors.join('\n') }}</pre>
    <template v-if="renderModel">
      <h2>Vue 只读渲染</h2>
      <div data-probe-render="vue" :style="{ width: renderWidth + 'px' }">
        <WeixueRenderVue :model-value="renderModel" />
      </div>
      <h2>HTML + 浏览器布局</h2>
      <div ref="htmlRoot" data-probe-render="html" :style="{ width: renderWidth + 'px' }" v-html="html" />
    </template>
  </main>
</template>

<style scoped>
.free-layout-probe-page h1 { font-size: 24px; margin-bottom: 12px; }
.free-layout-probe-page > p { color: #64748b; margin-bottom: 18px; }
.probe-controls { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; margin-bottom: 18px; }
.probe-controls button { padding: 6px 12px; cursor: pointer; }
.probe-controls label { display: flex; align-items: center; gap: 8px; }
.free-layout-probe-page > h2 { margin: 24px 0 16px; font-size: 20px; }
</style>
