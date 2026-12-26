<template>
  <node-view-wrapper
    :class="[
      'custom-image-wrapper',
      node.attrs.display,
      `align-${node.attrs.alignment}`,
    ]"
  >
    <figure :class="{ 'is-selected': selected }">
      <div
        v-if="!node.attrs.src && node.attrs.status !== 'uploading'"
        class="placeholder-box"
        contenteditable="false"
      >
        <div class="icon">🖼️</div>
        <div class="tips">支持点击上传、拖拽图片到编辑器、直接粘贴截图</div>
        <div class="actions">
          <label class="btn btn-primary">
            上传图片
            <input type="file" accept="image/*" @change="onFileSelect" hidden />
          </label>
        </div>
      </div>

      <div
        v-else
        class="media-container"
        :class="[node.attrs.status, { 'is-blank-mode': blankMode }]"
        :style="containerStyles"
        contenteditable="false"
        @click="clearBlankSelection"
      >
        <img
          :src="node.attrs.src"
          :style="{ width: computedWidth, height: computedHeight, display: computedDisplay }"
          class="main-img"
          ref="imageElement"
          @click="handleImageClick"
          @dblclick="openImageEditor"
          @load="onImageLoad"
        />

        <div v-if="blankRegions.length" class="image-blank-layer" :class="{ 'is-drawing': blankMode }">
          <div
            v-for="blank in blankRegions"
            :key="blank._key"
            class="image-blank-region"
            :class="{ 'is-selected': selectedBlankId === blank.id }"
            :style="imageBlankStyle(blank)"
            @pointerdown.stop.prevent="startBlankMove($event, blank)"
            @click.stop="selectBlank(blank.id)"
          >
            <span class="image-blank-label">{{ imageBlankAnswerLabel(blank) }}</span>
            <button
              type="button"
              class="image-blank-delete"
              title="删除挖空"
              aria-label="删除挖空"
              @pointerdown.stop
              @click.stop.prevent="removeImageBlank(blank.id)"
            >×</button>
            <span
              v-for="handle in blankResizeHandles"
              :key="handle"
              class="image-blank-handle"
              :class="`is-${handle}`"
              @pointerdown.stop.prevent="startBlankResize($event, blank, handle)"
            />
          </div>
        </div>

        <!-- Resize Handles -->
        <div v-if="selected && node.attrs.status === 'success'" class="image-resizer resizer-tl" @mousedown.prevent="startResize($event, 'tl')"></div>
        <div v-if="selected && node.attrs.status === 'success'" class="image-resizer resizer-tr" @mousedown.prevent="startResize($event, 'tr')"></div>
        <div v-if="selected && node.attrs.status === 'success'" class="image-resizer resizer-bl" @mousedown.prevent="startResize($event, 'bl')"></div>
        <div v-if="selected && node.attrs.status === 'success'" class="image-resizer resizer-br" @mousedown.prevent="startResize($event, 'br')"></div>

        <div v-if="node.attrs.status === 'uploading'" class="status-overlay">
          <div class="loader"></div>
          <span>正在同步至云端...</span>
        </div>

        <div v-if="node.attrs.status === 'error'" class="status-overlay error">
          <p>⚠️ 上传失败</p>
          <div class="error-actions">
            <button type="button" @click="deleteNode" class="btn btn-danger">删除</button>
            <label class="btn btn-primary"
              >重试 <input type="file" @change="onFileSelect" hidden
            /></label>
          </div>
        </div>
      </div>

      <div 
        v-if="node.attrs.status === 'success' && (node.attrs.caption || selected)" 
        class="caption-container"
        contenteditable="false"
      >
        <input 
          type="text" 
          class="caption-input" 
          placeholder="编辑描述" 
          :value="node.attrs.caption" 
          @input="updateMeta('caption', $event.target.value)" 
        />
      </div>

      <div
        v-if="node.attrs.status === 'success' && selected"
        ref="toolbarRef"
        class="WXE-format-bubble-menu floating-toolbar"
        :style="toolbarStyles"
        contenteditable="false"
      >
        <div class="menu-inner">
          <div class="size-mode-tabs" role="tablist">
            <button
              type="button"
              class="size-mode-tab"
              role="tab"
              :aria-selected="sizeMode === 'auto'"
              :class="{ 'is-active': sizeMode === 'auto' }"
              title="按图片原始尺寸显示（最大不超过容器宽度）"
              @click="setSizeMode('auto')"
            >
              自适应
            </button>
            <button
              type="button"
              class="size-mode-tab"
              role="tab"
              :aria-selected="sizeMode === 'fixed'"
              :class="{ 'is-active': sizeMode === 'fixed' }"
              title="指定具体像素尺寸，可选择后插入图片框"
              @click="setSizeMode('fixed')"
            >
              具体尺寸
            </button>
          </div>

          <template v-if="sizeMode === 'fixed'">
            <div class="divider"></div>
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
              <span class="size-separator">×</span>
              <input 
                type="text" 
                class="size-input" 
                placeholder="高" 
                :value="displayHeight" 
                @change="updateSize('height', $event.target.value)"
                @keydown.enter.prevent="updateSize('height', $event.target.value)"
              />
            </div>

            <div class="divider"></div>
            <span class="menu-label">比例</span>
            <div class="size-inputs">
              <input
                type="text"
                class="size-input scale-input"
                placeholder="%"
                :value="displayScale"
                @change="updateScale($event.target.value)"
                @keydown.enter.prevent="updateScale($event.target.value)"
              />
              <span class="size-separator">%</span>
            </div>
          </template>

          <div class="divider"></div>
          <span class="menu-label">显示</span>
          <button
            type="button"
            @click="updateMeta('display', 'block')"
            class="menu-btn"
            :class="{ 'is-active': node.attrs.display === 'block' }"
          >
            块状
          </button>
          <button
            type="button"
            @click="updateMeta('display', 'inline')"
            class="menu-btn"
            :class="{ 'is-active': node.attrs.display === 'inline' }"
          >
            行内
          </button>

          <div class="divider"></div>
          <button
            type="button"
            class="menu-btn image-blank-toggle"
            :class="{ 'is-active': blankMode }"
            :disabled="sizeMode !== 'fixed'"
            :title="sizeMode === 'fixed' ? '在图片上绘制挖空区域' : '切换到「具体尺寸」后才能插入图片框'"
            @click.stop="toggleBlankMode"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="4" y="5" width="16" height="14" rx="1" /></svg>
            <span>图片框</span>
          </button>

          <template v-if="node.attrs.display === 'block'">
            <div class="divider"></div>
            <span class="menu-label">对齐</span>
            <button
              type="button"
              @click="updateMeta('alignment', 'left')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.alignment === 'left' }"
              title="左对齐"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="3" y1="6" x2="15" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="15" y2="18"/></svg>
            </button>
            <button
              type="button"
              @click="updateMeta('alignment', 'center')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.alignment === 'center' }"
              title="居中对齐"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="6" y1="6" x2="18" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="6" y1="18" x2="18" y2="18"/></svg>
            </button>
            <button
              type="button"
              @click="updateMeta('alignment', 'right')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.alignment === 'right' }"
              title="右对齐"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="9" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="9" y1="18" x2="21" y2="18"/></svg>
            </button>
          </template>

          <template v-if="node.attrs.display === 'inline'">
            <div class="divider"></div>
            <span class="menu-label">垂直对齐</span>
            <button
              type="button"
              @click="updateMeta('verticalAlign', 'top')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.verticalAlign === 'top' }"
            >
              顶
            </button>
            <button
              type="button"
              @click="updateMeta('verticalAlign', 'middle')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.verticalAlign === 'middle' }"
            >
              中
            </button>
            <button
              type="button"
              @click="updateMeta('verticalAlign', 'bottom')"
              class="menu-btn"
              :class="{ 'is-active': node.attrs.verticalAlign === 'bottom' }"
            >
              底
            </button>
          </template>

          <div class="divider"></div>
          <button
            type="button"
            @click="deleteNode"
            class="menu-btn text-red"
            title="删除"
          >
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"></path><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"></path><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"></path></svg>
          </button>
        </div>
      </div>

    </figure>
    <ImageEditorModal
      v-if="showEditor"
      :visible="showEditor"
      :src="node.attrs.src"
      :uploadOptions="extension.options"
      @close="showEditor = false"
      @save="onEditorSave"
    />
  </node-view-wrapper>
</template>

<script setup>
import { computed, nextTick, ref, onUnmounted, onMounted, watch } from "vue";
import { nodeViewProps, NodeViewWrapper } from "@tiptap/vue-3";
import { isImageFile, uploadEditorImage } from "../utils/imageUpload";
import ImageEditorModal from "../components/ImageEditorModal.vue";
import {
  generateImageBlankKey,
  imageBlankAnswerLabel,
  nextImageBlankOrder,
  normalizeImageBlankRegions,
} from "../utils/imageBlank";

const props = defineProps(nodeViewProps);
const imageElement = ref(null);
const toolbarRef = ref(null);
const toolbarStyles = ref({ visibility: "hidden" });
const blankMode = ref(false);
const selectedBlankId = ref(null);
const blankResizeHandles = ["nw", "sw", "se"];
const blankInteraction = ref(null);
const MIN_BLANK_WIDTH_PX = 32;
const MIN_BLANK_HEIGHT_PX = 24;

const blankRegions = computed(() => normalizeImageBlankRegions(props.node.attrs.blanks));

const getImageRect = () => imageElement.value?.getBoundingClientRect?.() || null;

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

const updateBlankRegions = (regions) => {
  props.updateAttributes({ blanks: normalizeImageBlankRegions(regions) });
};

const toggleBlankMode = () => {
  // 挖空区域按图片百分比坐标存储，只有在确定了像素尺寸后才能稳定绘制
  if (sizeMode.value !== "fixed") return;
  blankMode.value = !blankMode.value;
  if (!blankMode.value) selectedBlankId.value = null;
};

const selectBlank = (id) => {
  selectedBlankId.value = id;
};

const clearBlankSelection = () => {
  if (blankInteraction.value) return;
  selectedBlankId.value = null;
};

const handleBlankSelectionPointerDown = (event) => {
  if (!selectedBlankId.value) return;
  const target = event.target;
  if (target instanceof Element && target.closest(".image-blank-region")) return;
  clearBlankSelection();
};

const imageBlankStyle = (blank) => ({
  left: `${blank.x}%`,
  top: `${blank.y}%`,
  width: `${blank.width}%`,
  height: `${blank.height}%`,
});

const handleImageClick = (event) => {
  if (!blankMode.value || sizeMode.value !== "fixed" || !imageElement.value) return;
  event.preventDefault();
  event.stopPropagation();
  const rect = getImageRect();
  if (!rect?.width || !rect.height) return;
  const width = Math.min(80, rect.width);
  const height = Math.min(40, rect.height);
  const x = clamp(event.clientX - rect.left - width / 2, 0, rect.width - width) / rect.width * 100;
  const y = clamp(event.clientY - rect.top - height / 2, 0, rect.height - height) / rect.height * 100;
  const order = nextImageBlankOrder(props.node.attrs.blanks);
  const id = generateImageBlankKey();
  const blank = {
    _type: "imageBlank",
    _key: id,
    id,
    order,
    x,
    y,
    width: width / rect.width * 100,
    height: height / rect.height * 100,
    answer: "",
    acceptedAnswers: [],
  };
  updateBlankRegions([...blankRegions.value, blank]);
  selectedBlankId.value = id;
  // 每次点击只插入一个挖空，插入后自动退出绘制模式。
  blankMode.value = false;
};

const removeImageBlank = (id) => {
  updateBlankRegions(blankRegions.value.filter((blank) => blank.id !== id));
  if (selectedBlankId.value === id) selectedBlankId.value = null;
};

const startBlankMove = (event, blank) => {
  selectedBlankId.value = blank.id;
  const rect = getImageRect();
  if (!rect?.width || !rect.height) return;
  blankInteraction.value = {
    type: "move",
    pointerId: event.pointerId,
    id: blank.id,
    startX: event.clientX,
    startY: event.clientY,
    origin: { x: blank.x, y: blank.y, width: blank.width, height: blank.height },
    imageWidth: rect.width,
    imageHeight: rect.height,
  };
  window.addEventListener("pointermove", moveBlankInteraction);
  window.addEventListener("pointerup", stopBlankInteraction);
  window.addEventListener("pointercancel", stopBlankInteraction);
};

const startBlankResize = (event, blank, handle) => {
  selectedBlankId.value = blank.id;
  const rect = getImageRect();
  if (!rect?.width || !rect.height) return;
  blankInteraction.value = {
    type: "resize",
    handle,
    pointerId: event.pointerId,
    id: blank.id,
    startX: event.clientX,
    startY: event.clientY,
    origin: { x: blank.x, y: blank.y, width: blank.width, height: blank.height },
    imageWidth: rect.width,
    imageHeight: rect.height,
  };
  window.addEventListener("pointermove", moveBlankInteraction);
  window.addEventListener("pointerup", stopBlankInteraction);
  window.addEventListener("pointercancel", stopBlankInteraction);
};

const moveBlankInteraction = (event) => {
  const interaction = blankInteraction.value;
  if (!interaction || interaction.pointerId !== event.pointerId) return;
  const dx = (event.clientX - interaction.startX) / interaction.imageWidth * 100;
  const dy = (event.clientY - interaction.startY) / interaction.imageHeight * 100;
  const minWidth = MIN_BLANK_WIDTH_PX / interaction.imageWidth * 100;
  const minHeight = MIN_BLANK_HEIGHT_PX / interaction.imageHeight * 100;
  const origin = interaction.origin;
  let next = { ...origin };

  if (interaction.type === "move") {
    next.x = clamp(origin.x + dx, 0, 100 - origin.width);
    next.y = clamp(origin.y + dy, 0, 100 - origin.height);
  } else {
    const handle = interaction.handle;
    if (handle.includes("w")) {
      const nextX = clamp(origin.x + dx, 0, origin.x + origin.width - minWidth);
      next.x = nextX;
      next.width = origin.width + origin.x - nextX;
    } else {
      next.width = clamp(origin.width + dx, minWidth, 100 - origin.x);
    }
    if (handle.includes("n")) {
      const nextY = clamp(origin.y + dy, 0, origin.y + origin.height - minHeight);
      next.y = nextY;
      next.height = origin.height + origin.y - nextY;
    } else {
      next.height = clamp(origin.height + dy, minHeight, 100 - origin.y);
    }
  }

  updateBlankRegions(blankRegions.value.map((blank) => blank.id === interaction.id ? { ...blank, ...next } : blank));
};

const stopBlankInteraction = (event) => {
  if (event && blankInteraction.value?.pointerId !== event.pointerId) return;
  blankInteraction.value = null;
  window.removeEventListener("pointermove", moveBlankInteraction);
  window.removeEventListener("pointerup", stopBlankInteraction);
  window.removeEventListener("pointercancel", stopBlankInteraction);
};

const handleBlankModeKeydown = (event) => {
  if (event.key !== "Escape" || !blankMode.value) return;
  blankMode.value = false;
  selectedBlankId.value = null;
};

const hasExplicitSize = (value) => {
  return value !== null && value !== undefined && value !== "" && value !== "auto";
};

const toNumericSize = (value) => {
  if (typeof value === "number" && Number.isFinite(value)) return value;
  if (typeof value !== "string") return null;

  const trimmed = value.trim();
  if (/^\d+(\.\d+)?$/.test(trimmed)) return Number(trimmed);
  if (/^\d+(\.\d+)?px$/.test(trimmed)) return Number(trimmed.slice(0, -2));
  return null;
};

const roundSize = (value) => Math.round(value * 100) / 100;

const getNaturalImageSize = () => {
  const naturalWidth = toNumericSize(actualWidth.value) || imageElement.value?.naturalWidth || null;
  const naturalHeight = toNumericSize(actualHeight.value) || imageElement.value?.naturalHeight || null;

  if (!naturalWidth || !naturalHeight) return null;
  return { width: naturalWidth, height: naturalHeight };
};

/**
 * 尺寸模式：
 * - auto：跟随图片原始尺寸（受容器 max-width 约束）
 * - fixed：使用具体像素尺寸
 *
 * 旧数据没有该字段，统一由 width / height 是否为 auto 推导，
 * 因此历史内容（width: "auto"）读取后仍然是自适应模式。
 */
const sizeMode = computed(() =>
  hasExplicitSize(props.node.attrs.width) || hasExplicitSize(props.node.attrs.height) ? "fixed" : "auto",
);

const computedWidth = computed(() => {
  const width = props.node.attrs.width;
  if (width && width !== "auto") {
    return typeof width === "number" ? `${width}px` : width;
  }
  // 自适应模式跟随图片原始尺寸，与 WeixueRenderVue / WeixueRenderHtml 保持一致，
  // 由 .main-img 的 max-width: 100% 负责约束最大宽度。
  return "auto";
});

const computedHeight = computed(() => {
  const height = props.node.attrs.height;
  if (height && height !== "auto") {
    return typeof height === "number" ? `${height}px` : height;
  }
  return "auto";
});

// 自适应模式下需要收缩到图片本身宽度，display: block 会把 auto 撑成容器宽度
const computedDisplay = computed(() => (sizeMode.value === "auto" ? "inline-block" : "block"));

const containerStyles = computed(() => {
  // 自适应模式让容器跟随图片尺寸：对齐由外层 align-* 的 text-align 保证，
  // 挖空层（inset: 0）也才能贴合图片而不是整个段落宽度
  if (sizeMode.value === "auto") return {};

  const width = props.node.attrs.width;
  if (props.node.attrs.display === "block" && (!width || width === "100%")) {
    return { width: "100%" };
  }

  return {};
});

const setSizeMode = (mode) => {
  if (mode === sizeMode.value) return;

  if (mode === "auto") {
    // 挖空绘制依赖确定的像素尺寸，回到自适应后停止绘制
    if (blankMode.value) {
      blankMode.value = false;
      selectedBlankId.value = null;
    }
    props.updateAttributes({ width: "auto", height: "auto" });
    nextTick(scheduleToolbarPosition);
    return;
  }

  setFixedSizeFromRendered();
};

const setFixedSizeFromRendered = () => {
  const naturalSize = getNaturalImageSize();
  const width = renderedWidth.value || naturalSize?.width || null;
  if (!width) return;

  let height = renderedHeight.value;
  if (!height && naturalSize) {
    height = roundSize((width / naturalSize.width) * naturalSize.height);
  }

  props.updateAttributes({
    width: roundSize(width),
    height: height ? roundSize(height) : "auto",
  });
  nextTick(scheduleToolbarPosition);
};

const actualWidth = ref('auto');
const actualHeight = ref('auto');
const renderedWidth = ref(0);
const renderedHeight = ref(0);

let resizeObserver = null;
let toolbarFrame = 0;
// 大图默认缩放只对「本次上传完成」的图片生效，避免加载历史数据时把已保存的 auto 改写成像素
let pendingAutoScale = false;

const scheduleToolbarPosition = () => {
  if (toolbarFrame) {
    cancelAnimationFrame(toolbarFrame);
  }

  toolbarFrame = requestAnimationFrame(() => {
    toolbarFrame = 0;
    updateToolbarPosition();
  });
};

const updateToolbarPosition = () => {
  const toolbarEl = toolbarRef.value;
  const imageEl = imageElement.value;

  if (!toolbarEl || !imageEl || !props.selected || props.node.attrs.status !== "success") {
    toolbarStyles.value = { visibility: "hidden" };
    return;
  }

  const toolbarRect = toolbarEl.getBoundingClientRect();
  const imageRect = imageEl.getBoundingClientRect();
  const viewportWidth = window.innerWidth || document.documentElement.clientWidth;
  const viewportHeight = window.innerHeight || document.documentElement.clientHeight;
  const editorRect = imageEl.closest(".ProseMirror")?.getBoundingClientRect();
  const margin = 8;

  if (!toolbarRect.width || !toolbarRect.height || !imageRect.width || !imageRect.height) {
    toolbarStyles.value = { visibility: "hidden" };
    return;
  }

  const minLeft = editorRect ? Math.max(margin, editorRect.left + margin) : margin;
  const maxRight = editorRect ? Math.min(viewportWidth - margin, editorRect.right - margin) : viewportWidth - margin;
  const availableWidth = Math.max(160, maxRight - minLeft);
  const toolbarWidth = Math.min(toolbarRect.width, availableWidth);
  let left = imageRect.left + imageRect.width / 2 - toolbarRect.width / 2;
  left = Math.min(Math.max(left, minLeft), Math.max(minLeft, maxRight - toolbarWidth));

  const topAbove = imageRect.top - toolbarRect.height - margin;
  const topBelow = imageRect.bottom + margin;
  let top = topAbove;

  if (topAbove < margin && topBelow + toolbarRect.height <= viewportHeight - margin) {
    top = topBelow;
  } else if (topAbove < margin) {
    top = Math.min(Math.max(imageRect.top + margin, margin), viewportHeight - toolbarRect.height - margin);
  }

  toolbarStyles.value = {
    visibility: "visible",
    left: `${Math.round(left)}px`,
    top: `${Math.round(top)}px`,
    maxWidth: `${Math.round(availableWidth)}px`,
  };
};

const setupImageResizeObserver = () => {
  if (resizeObserver) {
    resizeObserver.disconnect();
    resizeObserver = null;
  }

  if (!imageElement.value) return;

  resizeObserver = new ResizeObserver((entries) => {
    for (let entry of entries) {
      renderedWidth.value = roundSize(entry.contentRect.width);
      renderedHeight.value = roundSize(entry.contentRect.height);
    }
    scheduleToolbarPosition();
  });
  resizeObserver.observe(imageElement.value);
};

const applyLargeImageDefaultScale = () => {
  if (!pendingAutoScale) return;
  if (props.node.attrs.status !== "success" || !props.node.attrs.src) return;
  if (hasExplicitSize(props.node.attrs.width) || hasExplicitSize(props.node.attrs.height)) {
    pendingAutoScale = false;
    return;
  }

  const naturalSize = getNaturalImageSize();
  if (!naturalSize) return; // 图片尚未加载完，等 onImageLoad 拿到原始尺寸后再处理
  pendingAutoScale = false;
  if (naturalSize.width < 1000 && naturalSize.height < 1000) return;

  props.updateAttributes({
    width: roundSize(naturalSize.width / 10),
    height: roundSize(naturalSize.height / 10),
  });
};

onMounted(() => {
  setupImageResizeObserver();
  window.addEventListener("keydown", handleBlankModeKeydown);
  window.addEventListener("pointerdown", handleBlankSelectionPointerDown);
  window.addEventListener("resize", scheduleToolbarPosition);
  window.addEventListener("scroll", scheduleToolbarPosition, true);
  nextTick(scheduleToolbarPosition);
});

// 仅在「本次上传完成」时对超大图套用默认缩放，历史数据加载不改写尺寸
watch(
  () => props.node.attrs.status,
  (next, prev) => {
    if (next !== "success" || !prev || prev === "success") return;
    pendingAutoScale = true;
    nextTick(applyLargeImageDefaultScale);
  },
);

onUnmounted(() => {
  if (resizeObserver) {
    resizeObserver.disconnect();
  }
  if (toolbarFrame) {
    cancelAnimationFrame(toolbarFrame);
  }
  window.removeEventListener("resize", scheduleToolbarPosition);
  window.removeEventListener("scroll", scheduleToolbarPosition, true);
  window.removeEventListener("keydown", handleBlankModeKeydown);
  window.removeEventListener("pointerdown", handleBlankSelectionPointerDown);
  stopBlankInteraction();
  document.removeEventListener("mousemove", onMouseMove);
  document.removeEventListener("mouseup", onMouseUp);
});

const displayWidth = computed(() => {
  const attrWidth = props.node.attrs.width;
  if (hasExplicitSize(attrWidth)) {
    const numericWidth = toNumericSize(attrWidth);
    return numericWidth !== null ? roundSize(numericWidth) : attrWidth;
  }

  const attrHeight = toNumericSize(props.node.attrs.height);
  const naturalSize = getNaturalImageSize();
  if (attrHeight !== null && naturalSize) {
    return roundSize((attrHeight / naturalSize.height) * naturalSize.width);
  }

  return renderedWidth.value || actualWidth.value;
});

const displayHeight = computed(() => {
  const attrHeight = props.node.attrs.height;
  if (hasExplicitSize(attrHeight)) {
    const numericHeight = toNumericSize(attrHeight);
    return numericHeight !== null ? roundSize(numericHeight) : attrHeight;
  }

  const attrWidth = toNumericSize(props.node.attrs.width);
  const naturalSize = getNaturalImageSize();
  if (attrWidth !== null && naturalSize) {
    return roundSize((attrWidth / naturalSize.width) * naturalSize.height);
  }

  return renderedHeight.value || actualHeight.value;
});

const currentScalePercent = computed(() => {
  const naturalSize = getNaturalImageSize();
  if (!naturalSize) return null;

  const attrWidth = toNumericSize(props.node.attrs.width);
  if (attrWidth !== null) {
    return (attrWidth / naturalSize.width) * 100;
  }

  const attrHeight = toNumericSize(props.node.attrs.height);
  if (attrHeight !== null) {
    return (attrHeight / naturalSize.height) * 100;
  }

  if (renderedWidth.value) {
    return (renderedWidth.value / naturalSize.width) * 100;
  }

  return 100;
});

const displayScale = computed(() => {
  const scale = currentScalePercent.value;
  return scale === null ? "" : roundSize(scale);
});

const onImageLoad = (e) => {
  if (e.target) {
    actualWidth.value = e.target.naturalWidth;
    actualHeight.value = e.target.naturalHeight;
    applyLargeImageDefaultScale();
    scheduleToolbarPosition();
  }
};

const updateSize = (dim, value) => {
  const trimmedValue = String(value ?? "").trim();
  let parsedValue = trimmedValue;
  if (trimmedValue && trimmedValue !== 'auto' && !isNaN(Number(trimmedValue))) {
    parsedValue = Number(trimmedValue);
  }
  if (!trimmedValue) parsedValue = 'auto';
  
  props.updateAttributes({ [dim]: parsedValue });
  nextTick(scheduleToolbarPosition);
};

const updateScale = (value) => {
  const scale = Number(String(value ?? "").replace("%", "").trim());
  const naturalSize = getNaturalImageSize();

  if (!Number.isFinite(scale) || scale <= 0 || !naturalSize) return;

  props.updateAttributes({
    width: roundSize(naturalSize.width * scale / 100),
    height: roundSize(naturalSize.height * scale / 100),
  });
  nextTick(scheduleToolbarPosition);
};

const showEditor = ref(false);

const openImageEditor = () => {
  if (props.node.attrs.status === 'success') {
    showEditor.value = true;
  }
};

const onEditorSave = (data) => {
  const scale = currentScalePercent.value ?? 100;
  const newWidth = data.width ? roundSize(data.width * scale / 100) : displayWidth.value;
  const newHeight = data.height ? roundSize(data.height * scale / 100) : displayHeight.value;

  props.updateAttributes({
    src: data.src,
    asset: data.asset || props.node.attrs.asset,
    width: newWidth,
    height: newHeight,
  });
  nextTick(scheduleToolbarPosition);
};

const updateMeta = (key, value) => {
  props.updateAttributes({ [key]: value });
  nextTick(scheduleToolbarPosition);
};

// --- 图片缩放逻辑 ---
let startX = 0;
let startWidth = 0;
let currentHandle = "";

const onMouseMove = (e) => {
  if (!startWidth) return;
  
  let dx = e.clientX - startX;
  // 如果是左侧的 handle，向左移动（负dx）意味着宽度增加
  if (currentHandle === "tl" || currentHandle === "bl") {
    dx = -dx;
  }
  
  const newWidth = Math.max(50, startWidth + dx); // 最小宽度50px
  const naturalSize = getNaturalImageSize();
  const nextAttrs = { width: newWidth };
  if (naturalSize) {
    nextAttrs.height = roundSize((newWidth / naturalSize.width) * naturalSize.height);
  }
  props.updateAttributes(nextAttrs);
  scheduleToolbarPosition();
};

const onMouseUp = () => {
  document.removeEventListener("mousemove", onMouseMove);
  document.removeEventListener("mouseup", onMouseUp);
  startWidth = 0;
  document.body.style.userSelect = "";
  document.body.style.cursor = "";
};

const startResize = (e, handle) => {
  if (!imageElement.value) return;
  startX = e.clientX;
  startWidth = imageElement.value.offsetWidth;
  currentHandle = handle;
  
  document.addEventListener("mousemove", onMouseMove);
  document.addEventListener("mouseup", onMouseUp);
  
  document.body.style.userSelect = "none";
  // 根据不同角设置不同的 cursor
  if (handle === "tl" || handle === "br") {
    document.body.style.cursor = "nwse-resize";
  } else {
    document.body.style.cursor = "nesw-resize";
  }
};

onUnmounted(() => {
  if (resizeObserver) {
    resizeObserver.disconnect();
  }
  if (toolbarFrame) {
    cancelAnimationFrame(toolbarFrame);
  }
  document.removeEventListener("mousemove", onMouseMove);
  document.removeEventListener("mouseup", onMouseUp);
});

watch(imageElement, () => {
  setupImageResizeObserver();
  nextTick(scheduleToolbarPosition);
});

// 图片节点失去选中状态后，不保留图片框绘制模式，避免切换到其他节点后
// 再次点击图片时意外插入挖空。重新选中图片后可通过工具栏再次开启。
watch(
  () => props.selected,
  (selected) => {
    if (!selected) {
      blankMode.value = false;
      selectedBlankId.value = null;
      stopBlankInteraction();
    }
  },
);

watch(
  () => [
    props.selected,
    props.node.attrs.status,
    props.node.attrs.src,
    props.node.attrs.width,
    props.node.attrs.height,
    props.node.attrs.display,
    props.node.attrs.alignment,
  ],
  () => {
    nextTick(scheduleToolbarPosition);
  },
  { flush: "post" }
);

// --- 核心上传逻辑 ---
const onFileSelect = async (event) => {
  const file = event.target.files?.[0];
  event.target.value = "";
  if (!isImageFile(file) || !props.extension.options.uploadHandler) return;

  const localPreview = URL.createObjectURL(file);
  props.updateAttributes({ src: localPreview, status: "uploading" });

  try {
    const result = await uploadEditorImage(file, {
      uploadHandler: props.extension.options.uploadHandler,
      uploadApi: props.extension.options.uploadApi,
      uploadPath: props.extension.options.uploadPath,
    });
    props.updateAttributes({
      src: result.url,
      asset: result.asset,
      status: "success",
    });
  } catch (error) {
    props.updateAttributes({ status: "error" });
  } finally {
    URL.revokeObjectURL(localPreview);
  }
};
</script>

<style scoped>
/* 🚀 核心布局样式与对齐逻辑 */
.custom-image-wrapper {
  position: relative;
  max-width: 100%;
}
.custom-image-wrapper figure {
  margin: 0;
  max-width: 100%;
}
.custom-image-wrapper.block {
  display: block;
  width: 100%;
}
.custom-image-wrapper.inline {
  display: inline-block;
  vertical-align: middle;
  margin: 0 0.5rem;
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

/* 占位盒样式 */
.placeholder-box {
  width: min(300px, 100%);
  max-width: 100%;
  box-sizing: border-box;
  padding: 2rem;
  background: #f8fafc;
  border: 2px dashed #cbd5e1;
  border-radius: 8px;
  text-align: center;
}
.actions {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px;
  margin-top: 1rem;
}
.tips {
  margin-top: 0.75rem;
  color: #64748b;
  font-size: 13px;
  line-height: 1.5;
}
.input-box {
  border: 1px solid #cbd5e1;
  padding: 6px 10px;
  border-radius: 4px;
  font-size: 13px;
  outline: none;
}

/* 工具栏与状态 UI */
.media-container {
  position: relative;
  display: inline-block;
  max-width: 100%;
  border-radius: 4px;
  overflow: visible; /* 允许 handle 溢出 */
}
.media-container.is-blank-mode .main-img {
  cursor: crosshair;
}
.image-blank-layer {
  position: absolute;
  z-index: 8;
  inset: 0;
  pointer-events: none;
}
.image-blank-region {
  position: absolute;
  box-sizing: border-box;
  border: 1px solid rgba(239, 68, 68, .8);
  background: rgba(248, 113, 113, .26);
  pointer-events: auto;
  cursor: move;
  user-select: none;
}
.image-blank-region.is-selected {
  border: 2px solid #2563eb;
  background: rgba(96, 165, 250, .24);
}
.image-blank-label {
  position: absolute;
  left: 4px;
  top: 3px;
  max-width: calc(100% - 8px);
  overflow: hidden;
  color: #b91c1c;
  font-size: 12px;
  font-weight: 600;
  line-height: 1;
  white-space: nowrap;
  text-overflow: ellipsis;
  text-shadow: 0 1px 2px rgba(255, 255, 255, .8);
  pointer-events: none;
}
.image-blank-region.is-selected .image-blank-label {
  color: #1d4ed8;
}
.image-blank-delete {
  position: absolute;
  z-index: 2;
  top: -10px;
  right: -10px;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 18px;
  height: 18px;
  min-height: 0;
  box-sizing: border-box;
  padding: 0;
  border: 1px solid #ef4444;
  border-radius: 50%;
  background: #fff;
  color: #dc2626;
  font-size: 14px;
  line-height: 1;
  cursor: pointer;
}
.image-blank-handle {
  position: absolute;
  z-index: 3;
  display: none;
  width: 8px;
  height: 8px;
  box-sizing: border-box;
  border: 1px solid #2563eb;
  border-radius: 50%;
  background: #fff;
}
.image-blank-region.is-selected .image-blank-handle { display: block; }
.image-blank-handle.is-nw { top: -5px; left: -5px; cursor: nwse-resize; }
.image-blank-handle.is-ne { top: -5px; right: -5px; cursor: nesw-resize; }
.image-blank-handle.is-sw { bottom: -5px; left: -5px; cursor: nesw-resize; }
.image-blank-handle.is-se { right: -5px; bottom: -5px; cursor: nwse-resize; }
.main-img {
  display: block;
  max-width: 100%;
}

.caption-container {
  margin-top: 8px;
  text-align: center;
}

.caption-input {
  border: 1px solid transparent;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 14px;
  color: #64748b;
  outline: none;
  text-align: center;
  width: 100%;
  max-width: 300px;
  background: transparent;
  transition: all 0.2s;
}

.caption-input:focus,
.caption-input:hover {
  border-color: #cbd5e1;
  background: #f8fafc;
}

/* Resize Handles */
.image-resizer {
  position: absolute;
  width: 10px;
  height: 10px;
  background-color: #fff;
  border: 1px solid #3b82f6;
  border-radius: 50%;
  z-index: 10;
}
.resizer-tl {
  top: -5px;
  left: -5px;
  cursor: nwse-resize;
}
.resizer-tr {
  top: -5px;
  right: -5px;
  cursor: nesw-resize;
}
.resizer-bl {
  bottom: -5px;
  left: -5px;
  cursor: nesw-resize;
}
.resizer-br {
  bottom: -5px;
  right: -5px;
  cursor: nwse-resize;
}

.status-overlay {
  position: absolute;
  inset: 0;
  background: rgba(255, 255, 255, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
}
.loader {
  width: 20px;
  height: 20px;
  border: 2px solid #3b82f6;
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
  position: fixed;
  top: 8px;
  left: 8px;
  z-index: 1000;
  max-width: calc(100vw - 16px);
  overflow-x: auto;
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
  width: max-content;
}

.menu-btn {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  min-width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  color: #475569;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  padding: 0 6px;
  transition: all 0.2s;
}

.menu-btn:hover {
  background: #f1f5f9;
  color: #0f172a;
}

.menu-btn.is-active {
  background: #e2e8f0;
  color: #0f172a;
}

.menu-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.menu-btn:disabled:hover {
  background: transparent;
  color: #475569;
}

.menu-label {
  font-size: 12px;
  color: #64748b;
  margin: 0 4px;
}

.divider {
  width: 1px;
  height: 16px;
  background: #e2e8f0;
  margin: 0 4px;
}

.text-red {
  color: #ef4444;
}

.text-red:hover {
  background: #fee2e2;
  color: #b91c1c;
}

.size-mode-tabs {
  display: flex;
  align-items: center;
  gap: 2px;
  padding: 2px;
  background: #f1f5f9;
  border-radius: 6px;
}
.size-mode-tab {
  height: 24px;
  padding: 0 10px;
  border: none;
  background: transparent;
  color: #475569;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
}
.size-mode-tab:hover {
  color: #0f172a;
}
.size-mode-tab.is-active {
  background: #ffffff;
  color: #0f172a;
  box-shadow: 0 1px 2px rgba(15, 23, 42, 0.12);
}

.size-inputs {
  display: flex;
  align-items: center;
  gap: 4px;
}
.size-input {
  width: 44px;
  padding: 2px 4px;
  border: 1px solid #cbd5e1;
  background: white;
  color: #334155;
  border-radius: 4px;
  font-size: 12px;
  text-align: center;
  outline: none;
}
.scale-input {
  width: 40px;
}
.size-input:focus {
  border-color: #3b82f6;
}
.size-separator {
  color: #94a3b8;
  font-size: 12px;
}
.btn-primary {
  background: #3b82f6;
  color: white;
  padding: 6px 12px;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  border: none;
}
</style>
