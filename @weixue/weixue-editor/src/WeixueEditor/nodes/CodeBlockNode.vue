<template>
  <node-view-wrapper class="custom-code-block">
    <div class="code-header" contenteditable="false">
      <div class="header-left">
        <span class="lang-badge"></span>
        <select v-model="selectedLanguage" @change="updateLanguage" class="lang-select">
          <option value="plaintext">Plain Text</option>
          <option value="javascript">JavaScript</option>
          <option value="typescript">TypeScript</option>
          <option value="html">HTML</option>
          <option value="css">CSS</option>
          <option value="python">Python</option>
          <option value="json">JSON</option>
          <option value="vue">Vue</option>
        </select>
      </div>
      
      <div class="header-right">
        <input 
          type="text" 
          v-model="filenameInput" 
          @input="updateFilename" 
          placeholder="文件名 (如 script.js)..." 
          class="filename-input"
        />
        <button type="button" @click="deleteNode" class="btn-delete" title="删除代码块">×</button>
      </div>
    </div>

    <pre><code><node-view-content /></code></pre>
  </node-view-wrapper>
</template>

<script setup>
import { ref } from 'vue'
import { NodeViewWrapper, NodeViewContent, nodeViewProps } from '@tiptap/vue-3'

const props = defineProps(nodeViewProps)

const selectedLanguage = ref(props.node.attrs.language || 'plaintext')
const filenameInput = ref(props.node.attrs.filename || '')

const updateLanguage = () => props.updateAttributes({ language: selectedLanguage.value })
const updateFilename = () => props.updateAttributes({ filename: filenameInput.value })
</script>

<style scoped>
.custom-code-block {
  border-radius: 8px;
  background-color: #1e1e1e;
  overflow: hidden;
  font-family: 'Fira Code', Consolas, monospace;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}

.code-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #2d2d2d;
  padding: 6px 12px;
  border-bottom: 1px solid #404040;
}

.header-left, .header-right { display: flex; align-items: center; gap: 8px; }

.lang-badge { color: #569cd6; font-weight: bold; font-size: 14px; }

.lang-select, .filename-input {
  background: #3c3c3c; color: #d4d4d4; border: 1px solid #555;
  padding: 4px 8px; border-radius: 4px; font-size: 12px; outline: none;
}
.lang-select:focus, .filename-input:focus { border-color: #3b82f6; }

.btn-delete {
  background: transparent; color: #888; border: none; font-size: 18px;
  cursor: pointer; border-radius: 4px; padding: 0 6px;
}
.btn-delete:hover { color: #ef4444; background: #444; }

.custom-code-block pre {
  margin: 0; padding: 16px; color: #d4d4d4; white-space: pre-wrap; word-break: break-all; font-size: 14px; line-height: 1.5;
}

.custom-code-block :deep(.ProseMirror-selectednode) { outline: none; }
</style>
