<script setup lang="ts">
import { ref, onBeforeUnmount, watch } from 'vue';
import type { EditorSelectionHandle, WeixueToolbarContext } from '../plugin/types';
import { insertEmptyContainer, isSelectionInFreeLayout, wrapSelectedParagraphs } from './commands';
const props=defineProps<{toolbar:WeixueToolbarContext}>();
let selection: EditorSelectionHandle | null=null;
const message=ref('');
const active=ref(false);
onBeforeUnmount(()=>{if(selection)props.toolbar.releaseSelection(selection);});
watch(()=>props.toolbar.editor,(editor,_previous,onCleanup)=>{
  const sync=()=>{active.value=!!editor && !editor.isDestroyed && isSelectionInFreeLayout(editor);};
  sync();
  editor?.on('selectionUpdate',sync);
  editor?.on('transaction',sync);
  onCleanup(()=>{editor?.off('selectionUpdate',sync);editor?.off('transaction',sync);});
},{immediate:true});
const capture=()=>{if(selection)props.toolbar.releaseSelection(selection);selection=props.toolbar.captureSelection();};
const run=()=>{
  const handle=selection ?? props.toolbar.captureSelection();selection=null;
  if (!handle) { message.value='请先把光标放在正文中。'; return; }
  if (!props.toolbar.restoreSelection(handle) || !props.toolbar.editor) {
    props.toolbar.releaseSelection(handle); message.value='原选区已失效，请重新选择正文。'; return;
  }
  if(isSelectionInFreeLayout(props.toolbar.editor)) {
    props.toolbar.releaseSelection(handle);
    active.value=true;
    message.value='当前已在自由布局区域中。';
    return;
  }
  const empty=props.toolbar.editor.state.selection.empty;
  const action=empty ? insertEmptyContainer : wrapSelectedParagraphs;
  message.value=action(props.toolbar,handle) ? '' : empty
    ? ''
    : '当前选区不能转换为自由布局，请选择连续的普通段落或标题。';
};
</script>
<template>
  <span class="free-layout-toolbar">
    <button type="button" :class="{ active }" :disabled="!toolbar.ready" :title="active ? '当前处于自由布局区域' : '自由布局'" aria-label="自由布局" :aria-pressed="active" @mousedown.prevent="capture" @click="run">
      <svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
        <rect x="3" y="3" width="18" height="18" rx="2" stroke-dasharray="3 3" />
        <rect x="9" y="8" width="7" height="7" rx="1" fill="currentColor" stroke="none" />
      </svg>
    </button>
    <span v-if="message" role="status">{{message}}</span>
  </span>
</template>
<style scoped>
.free-layout-toolbar {display:inline-flex;gap:6px;align-items:center;}
button {font:inherit;border:1px solid #cbd5e1;border-radius:4px;background:white;padding:4px;display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;color:#334155;cursor:pointer;}
button.active {border-color:#fb923c;background:#fff7ed;color:#ea580c;}
[role=status] {font-size:12px;color:#9a3412;}
</style>
