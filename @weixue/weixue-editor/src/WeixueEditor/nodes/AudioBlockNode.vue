<template>
  <node-view-wrapper
    :class="[
      'custom-audio-wrapper',
      `align-${node.attrs.alignment}`,
    ]"
  >
    <figure :class="{ 'is-selected': selected }">
      <div
        v-if="!node.attrs.src && node.attrs.status !== 'uploading'"
        class="placeholder-box"
        contenteditable="false"
      >
        <div class="icon-box">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M9 18V5l12-2v13" />
            <circle cx="6" cy="18" r="3" />
            <circle cx="18" cy="16" r="3" />
          </svg>
        </div>
        <div class="tips">支持上传音频文件，上传中可直接预览</div>
        <div class="actions">
          <label class="btn btn-primary">
            上传音频
            <input type="file" accept="audio/*" @change="onFileSelect" hidden />
          </label>
        </div>
      </div>

      <div
        v-else
        class="media-container"
        :class="node.attrs.status"
        contenteditable="false"
      >
        <div class="audio-panel" :style="{ width: computedWidth }">
          <audio
            class="main-audio"
            :src="node.attrs.src"
            controls
            preload="metadata"
          />
        </div>

        <div v-if="node.attrs.status === 'uploading'" class="status-overlay">
          <div class="loader"></div>
          <span>正在同步至云端...</span>
        </div>

        <div v-if="node.attrs.status === 'error'" class="status-overlay error">
          <p>上传失败</p>
          <div class="error-actions">
            <button type="button" @click="deleteNode" class="btn btn-danger">删除</button>
            <label class="btn btn-primary">
              重试
              <input type="file" accept="audio/*" @change="onFileSelect" hidden />
            </label>
          </div>
        </div>
      </div>

      <div
        v-if="node.attrs.status === 'success' && selected"
        class="WXE-format-bubble-menu floating-toolbar"
        contenteditable="false"
      >
        <div class="menu-inner">
          <span class="menu-label">尺寸</span>
          <div class="size-inputs">
            <input
              type="text"
              class="size-input"
              placeholder="宽"
              :value="displayWidth"
              @change="updateSize('width', $event.target.value)"
              @keydown.enter.prevent="updateSize('width', $event.target.value)"
            />
          </div>

          <div class="divider"></div>
          <span class="menu-label">对齐</span>
          <button
            type="button"
            @click="updateMeta('alignment', 'left')"
            class="menu-btn"
            :class="{ 'is-active': node.attrs.alignment === 'left' }"
            title="左对齐"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="3" y1="6" x2="15" y2="6" />
              <line x1="3" y1="12" x2="21" y2="12" />
              <line x1="3" y1="18" x2="15" y2="18" />
            </svg>
          </button>
          <button
            type="button"
            @click="updateMeta('alignment', 'center')"
            class="menu-btn"
            :class="{ 'is-active': node.attrs.alignment === 'center' }"
            title="居中对齐"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="6" y1="6" x2="18" y2="6" />
              <line x1="3" y1="12" x2="21" y2="12" />
              <line x1="6" y1="18" x2="18" y2="18" />
            </svg>
          </button>
          <button
            type="button"
            @click="updateMeta('alignment', 'right')"
            class="menu-btn"
            :class="{ 'is-active': node.attrs.alignment === 'right' }"
            title="右对齐"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="9" y1="6" x2="21" y2="6" />
              <line x1="3" y1="12" x2="21" y2="12" />
              <line x1="9" y1="18" x2="21" y2="18" />
            </svg>
          </button>

          <div class="divider"></div>
          <button type="button" @click="deleteNode" class="menu-btn text-red" title="删除">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M3 6h18" />
              <path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6" />
              <path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2" />
            </svg>
          </button>
        </div>
      </div>
    </figure>
  </node-view-wrapper>
</template>

<script setup>
import { computed, onUnmounted } from "vue";
import { nodeViewProps, NodeViewWrapper } from "@tiptap/vue-3";
import { isAudioFile, uploadEditorMedia } from "../utils/imageUpload";

const props = defineProps(nodeViewProps);

let localPreview = null;

const computedWidth = computed(() => {
  const width = props.node.attrs.width;
  if (width && width !== "auto") {
    return typeof width === "number" ? `${width}px` : width;
  }
  return "620px";
});

const displayWidth = computed(() => {
  if (props.node.attrs.width && props.node.attrs.width !== "auto") {
    return Math.round(Number(props.node.attrs.width) * 100) / 100;
  }
  return "auto";
});

const revokeLocalPreview = () => {
  if (localPreview) {
    URL.revokeObjectURL(localPreview);
    localPreview = null;
  }
};

onUnmounted(revokeLocalPreview);

const updateMeta = (key, value) => {
  props.updateAttributes({ [key]: value });
};

const updateSize = (dim, value) => {
  let parsedValue = value;
  if (value && value !== "auto" && !isNaN(Number(value))) {
    parsedValue = Number(value);
  }
  if (!value) parsedValue = "auto";

  props.updateAttributes({ [dim]: parsedValue });
};

const onFileSelect = async (event) => {
  const file = event.target.files?.[0];
  event.target.value = "";
  if (!isAudioFile(file) || !props.extension.options.uploadHandler) return;

  revokeLocalPreview();
  localPreview = URL.createObjectURL(file);
  props.updateAttributes({
    src: localPreview,
    status: "uploading",
    fileName: file.name,
    mimeType: file.type,
    size: file.size,
  });

  try {
    const result = await uploadEditorMedia(file, {
      uploadHandler: props.extension.options.uploadHandler,
      uploadApi: props.extension.options.uploadApi,
      uploadPath: props.extension.options.uploadPath,
      mediaType: "audio",
    });
    props.updateAttributes({
      src: result.url,
      asset: result.asset,
      fileName: result.fileName || file.name,
      mimeType: result.mimeType || file.type,
      size: result.size || file.size,
      status: "success",
      uploadId: null,
    });
  } catch (error) {
    props.updateAttributes({ status: "error" });
  } finally {
    revokeLocalPreview();
  }
};
</script>

<style scoped>
.custom-audio-wrapper {
  display: block;
  width: 100%;
  margin: 1em 0;
  position: relative;
}

.align-left {
  text-align: left;
}

.align-center {
  text-align: center;
}

.align-right {
  text-align: right;
}

figure {
  margin: 0;
  position: relative;
}

.placeholder-box {
  width: 360px;
  max-width: 100%;
  padding: 24px;
  background: #f8fafc;
  border: 2px dashed #cbd5e1;
  border-radius: 8px;
  text-align: center;
}

.icon-box {
  width: 34px;
  height: 34px;
  margin: 0 auto;
  color: #2563eb;
}

.icon-box svg {
  width: 100%;
  height: 100%;
}

.tips {
  margin-top: 10px;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}

.actions,
.error-actions {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-top: 14px;
}

.media-container {
  position: relative;
  display: inline-block;
  max-width: 100%;
}

.audio-panel {
  max-width: 100%;
  text-align: left;
}

.main-audio {
  display: block;
  width: 100%;
}

.status-overlay {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.72);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  border-radius: 8px;
  color: #334155;
}

.loader {
  width: 20px;
  height: 20px;
  border: 2px solid #2563eb;
  border-top-color: transparent;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.floating-toolbar {
  position: absolute;
  top: 8px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 50;
}

.WXE-format-bubble-menu {
  background: white;
  border: 1px solid #e2e8f0;
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
  border-radius: 8px;
  padding: 4px;
  width: max-content;
}

.menu-inner {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-wrap: nowrap;
  white-space: nowrap;
}

.menu-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  min-width: 28px;
  height: 28px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: #475569;
  cursor: pointer;
  font-size: 14px;
  padding: 0 6px;
}

.menu-btn:hover {
  background: #f1f5f9;
  color: #0f172a;
}

.menu-btn.is-active {
  background: #e2e8f0;
  color: #0f172a;
}

.menu-label {
  margin: 0 4px;
  color: #64748b;
  font-size: 12px;
}

.divider {
  width: 1px;
  height: 16px;
  margin: 0 4px;
  background: #e2e8f0;
}

.size-inputs {
  display: flex;
  align-items: center;
  gap: 4px;
}

.size-input {
  width: 56px;
  height: 26px;
  padding: 0 6px;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  font-size: 12px;
}

.text-red {
  color: #ef4444;
}

.text-red:hover {
  background: #fee2e2;
  color: #b91c1c;
}

.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 30px;
  padding: 0 12px;
  border: none;
  border-radius: 4px;
  font-size: 13px;
  cursor: pointer;
}

.btn-primary {
  background: #2563eb;
  color: #fff;
}

.btn-danger {
  background: #fee2e2;
  color: #b91c1c;
}
</style>
