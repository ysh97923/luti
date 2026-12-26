<template>
  <div v-if="visible" class="image-editor-modal">
    <div class="modal-overlay" @click="close"></div>
    <div class="modal-content">
      <div class="modal-header">
        <h3>图片编辑</h3>
        <button type="button" class="close-btn" @click="close">×</button>
      </div>
      <div class="modal-body">
        <div class="editor-container">
          <img ref="imageRef" :src="src" alt="Editor Image" class="editor-image" crossorigin="anonymous" />
        </div>
      </div>
      <div class="modal-footer">
        <div class="tools">
          <button type="button" class="tool-btn" @click="rotate(-90)">↺ 左转</button>
          <button type="button" class="tool-btn" @click="rotate(90)">↻ 右转</button>
          <button type="button" class="tool-btn" @click="zoom(0.1)">+ 放大</button>
          <button type="button" class="tool-btn" @click="zoom(-0.1)">- 缩小</button>
          <button type="button" class="tool-btn" @click="reset">⟲ 重置</button>
        </div>
        <div class="actions">
          <button type="button" class="btn btn-secondary" @click="close">取消</button>
          <button type="button" class="btn btn-primary" @click="save" :disabled="saving">
            {{ saving ? '保存中...' : '保存修改' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue';
// @ts-ignore
import Cropper from 'cropperjs';
import 'cropperjs/dist/cropper.css';

const props = defineProps<{
  visible: boolean;
  src: string;
  uploadOptions?: {
    uploadHandler?: any;
    uploadApi?: string | null;
    uploadPath?: string | null;
  };
}>();

const emit = defineEmits<{
  (e: 'close'): void;
  (e: 'save', data: { src: string; asset?: any; width?: number; height?: number }): void;
}>();

const imageRef = ref<HTMLImageElement | null>(null);
const cropper = ref<any>(null);
const saving = ref(false);

watch(() => props.visible, async (newVal: boolean) => {
  if (newVal) {
    await nextTick();
    initCropper();
  } else {
    destroyCropper();
  }
}, { immediate: true });

onMounted(() => {
  if (props.visible) {
    // Also try to init on mount just in case immediate watcher doesn't catch the DOM
    nextTick(() => {
      initCropper();
    });
  }
});

const initCropper = () => {
  if (imageRef.value && !cropper.value) {
    if (!imageRef.value.complete) {
      // If image is not loaded yet, wait for load event
      imageRef.value.addEventListener('load', initCropper, { once: true });
      return;
    }
    cropper.value = new Cropper(imageRef.value, {
      viewMode: 1,
      dragMode: 'move',
      autoCropArea: 1,
      restore: false,
      guides: true,
      center: true,
      highlight: false,
      cropBoxMovable: true,
      cropBoxResizable: true,
      toggleDragModeOnDblclick: false,
    } as any);
  }
};

const destroyCropper = () => {
  if (cropper.value) {
    cropper.value.destroy();
    cropper.value = null;
  }
};

onUnmounted(() => {
  destroyCropper();
});

const rotate = (degree: number) => {
  cropper.value?.rotate(degree);
};

const zoom = (ratio: number) => {
  cropper.value?.zoom(ratio);
};

const reset = () => {
  cropper.value?.reset();
};

const close = () => {
  emit('close');
};

const save = async () => {
  if (!cropper.value) return;
  saving.value = true;
  
  try {
    // 获取裁剪后的画布
    const canvas = cropper.value.getCroppedCanvas({
      maxWidth: 2048,
      maxHeight: 2048,
      imageSmoothingEnabled: true,
      imageSmoothingQuality: 'high',
    });
    
    const newWidth = canvas.width;
    const newHeight = canvas.height;

    canvas.toBlob(async (blob: Blob | null) => {
      if (!blob) {
        saving.value = false;
        return;
      }

      // 如果有上传处理函数，则上传新图片
      if (props.uploadOptions?.uploadHandler) {
        const file = new File([blob], 'cropped-image.png', { type: 'image/png' });
        try {
          const { uploadEditorImage } = await import('../utils/imageUpload');
          const result = await uploadEditorImage(file, {
            uploadHandler: props.uploadOptions.uploadHandler,
            uploadApi: props.uploadOptions.uploadApi,
            uploadPath: props.uploadOptions.uploadPath,
          });
          emit('save', { src: result.url, asset: result.asset, width: newWidth, height: newHeight });
        } catch (error) {
          console.error('Failed to upload cropped image', error);
          // 降级使用本地 base64
          const url = URL.createObjectURL(blob);
          emit('save', { src: url, width: newWidth, height: newHeight });
        }
      } else {
        // 没有上传处理，直接使用 base64
        const url = URL.createObjectURL(blob);
        emit('save', { src: url, width: newWidth, height: newHeight });
      }
      saving.value = false;
      close();
    }, 'image/png');
  } catch (error) {
    console.error('Failed to crop image', error);
    saving.value = false;
  }
};
</script>

<style scoped>
.image-editor-modal {
  position: fixed;
  inset: 0;
  z-index: 9999;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-overlay {
  position: absolute;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
}

.modal-content {
  position: relative;
  background: white;
  border-radius: 8px;
  width: 90vw;
  max-width: 800px;
  height: 80vh;
  max-height: 600px;
  display: flex;
  flex-direction: column;
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.2);
  overflow: hidden;
}

.modal-header {
  padding: 16px 20px;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.modal-header h3 {
  margin: 0;
  font-size: 18px;
  color: #1e293b;
}

.close-btn {
  background: transparent;
  border: none;
  font-size: 24px;
  color: #64748b;
  cursor: pointer;
  line-height: 1;
}

.close-btn:hover {
  color: #0f172a;
}

.modal-body {
  flex: 1;
  background: #f1f5f9;
  padding: 20px;
  min-height: 0;
}

.editor-container {
  width: 100%;
  height: 100%;
  background: repeating-conic-gradient(
    #cbd5e1 0%,
    #cbd5e1 25%,
    transparent 0%,
    transparent 50%
  ) 50% / 20px 20px;
}

.editor-image {
  max-width: 100%;
  display: block;
}

.modal-footer {
  padding: 16px 20px;
  border-top: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tools {
  display: flex;
  gap: 8px;
}

.tool-btn {
  padding: 6px 12px;
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  color: #475569;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.tool-btn:hover {
  background: #e2e8f0;
  color: #0f172a;
}

.actions {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 8px 16px;
  border-radius: 4px;
  font-size: 14px;
  cursor: pointer;
  border: none;
  font-weight: 500;
}

.btn-secondary {
  background: #f1f5f9;
  color: #475569;
}

.btn-secondary:hover {
  background: #e2e8f0;
}

.btn-primary {
  background: #3b82f6;
  color: white;
}

.btn-primary:hover {
  background: #2563eb;
}

.btn-primary:disabled {
  background: #94a3b8;
  cursor: not-allowed;
}
</style>
