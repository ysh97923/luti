<template>
  <NewEditor
      ref="editorRef"
      v-model="articleData"
      placeholder="请在此输入文章内容..."
      @update:markers="onMarkersUpdate"
      :upload-handler="myOssUploader"
      :upload-api="uploadApi"
      :upload-path="uploadPath"
      :show-label="false"
      :plugins="plugins"
      @plugins-ready="pluginStatus = 'ready'"
      @plugin-event="onPluginEvent"
      @plugin-error="onPluginError"
  >
    <template #toolbar="context">
      <div class="business-toolbar" data-testid="business-toolbar">
        <button
          type="button"
          data-testid="insert-business-blank"
          :disabled="!context.ready"
          @mousedown.prevent
          @click="insertBusinessBlank(context)"
        >
          插入业务空白栏
        </button>
        <button
          type="button"
          data-testid="insert-business-blank-async"
          :disabled="!context.ready"
          @mousedown.prevent
          @click="insertBusinessBlankAsync(context)"
        >
          异步插入
        </button>
        <span data-testid="plugin-status">{{ pluginStatus }}</span>
      </div>
    </template>
  </NewEditor>
  <div class="business-plugin-diagnostics" aria-live="polite">
    <output data-testid="business-blank-model-count">{{ businessBlankEntries.length }}</output>
    <output data-testid="business-blank-marker-count">{{ pluginMarkers.length }}</output>
    <output data-testid="business-blank-keys">{{ businessBlankKeys.join(",") }}</output>
    <output data-testid="business-blank-event">{{ JSON.stringify(lastPluginEvent) }}</output>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import NewEditor from "../WeixueEditor/NewEditor.vue";
import {myOssUploader} from "../utils/imageUpload";// 确保路径指向你上传 imageUpload.ts 的位置
import { configureWeixueEditorPlugin } from "../WeixueEditor/plugin";
import { businessBlankBarPlugin } from "../examples/businessBlankBarPlugin";

const editorRef = ref(null);
const pluginStatus = ref("loading");
const plugins = [configureWeixueEditorPlugin(
  businessBlankBarPlugin,
  { defaultAppearance: "underline", defaultWidth: "medium" },
  "business-blank-bar:v1:underline:medium",
)];

const insertBusinessBlank = (context) => {
  const api = context.plugins.get("example.business-blank-bar");
  if (!api) return;
  context.insertContent(api.createContent());
};

const insertBusinessBlankAsync = async (context) => {
  const selection = context.captureSelection();
  if (!selection) return;
  pluginStatus.value = "waiting";
  await new Promise((resolve) => setTimeout(resolve, 350));
  const api = context.plugins.get("example.business-blank-bar");
  const inserted = api && context.insertContent(api.createContent({ width: "large" }), {
    selection,
    focus: true,
  });
  if (!inserted) context.releaseSelection(selection);
  pluginStatus.value = inserted ? "ready" : "selection-invalid";
};

const onPluginEvent = (event) => {
  lastPluginEvent.value = event;
  pluginStatus.value = `${event.pluginId}:${event.name}`;
};

const onPluginError = (error) => {
  pluginStatus.value = `${error.code}`;
};

// 图片上传配置
const uploadApi = ref("tiku/system/file/get-sign-for-oss-upload"); // 后端签名接口
const uploadPath = ref("articles/images"); // 自定义上传路径，由外部父页面传入

// 🚀 核心：初始化时直接赋给变量
// 1. 模拟：数据库里取出来的 Portable Text 文章内容
const articleData = ref([
  {
    _key: "57cb2ab8-911d-4b40-ac10-07137537051b",
    _type: "block",
    style: "normal",
    children: [
      {
        _key: "sdwb9i9e",
        _type: "span",
        text: "Biologists, who commonly study",
        marks: [],
      },
      {
        _key: "vehijdua",
        _type: "span",
        text: " the",
        marks: ["q-mark-vrkfzcl4"],
      },
      {
        _key: "4k7l9vx2",
        _type: "paragraphMarker",
        id: "p-anchor-0cmbp7vd",
      },
      {
        _key: "27kae0y6",
        _type: "span",
        text: " dis",
        marks: ["q-mark-vrkfzcl4"],
      },
      {
        _key: "l2z3xlvj",
        _type: "span",
        text: "tribution of plant and animal species in different environments - their biogeography - strive",
        marks: [],
      },
      {
        _key: "hpwmfps5",
        _type: "insertSquare",
        id: "sq-miyb5cav",
      },
      {
        _key: "8q9pb12o",
        _type: "span",
        text: "to develop interpretations or explanation of the patterns of species distribution, but these may be incorrect if the effects of human beings are not taken ",
        marks: [],
      },
      {
        _key: "aktqjzpj",
        _type: "span",
        text: "into ",
        marks: ["q-mark-a2aa8eoc"],
      },
      {
        _key: "v240ppvq",
        _type: "span",
        text: "consideration. In  some  cases,  these  effects  may  be  accidental ; for example, some species of rat were unintentionally ",
        marks: [],
      },
      {
        _key: "a03v4hu2",
        _type: "blank",
        id: "blank-9zzsctkp",
        mark: [
          {
            value: "t",
            is_input: true,
          },
          {
            value: "r",
            is_input: true,
          },
          {
            value: "a",
            is_input: true,
          },
          {
            value: "n",
            is_input: true,
          },
          {
            value: "s",
            is_input: true,
          },
          {
            value: "p",
            is_input: false,
          },
          {
            value: "o",
            is_input: false,
          },
          {
            value: "r",
            is_input: false,
          },
          {
            value: "t",
            is_input: false,
          },
          {
            value: "e",
            is_input: false,
          },
          {
            value: "d",
            is_input: false,
          },
        ],
        original: "transported",
      },
      {
        _key: "1j7g9tyc",
        _type: "span",
        text: " aboard ships from Europe to the islands of the South Pacific. In other cases, species distributions may have been deliberately modified by human beings. The Polynesians in the South Pacific intentionally moved the kumara (sweet potato) to islands in that region to provide the population with a new food crop.",
        marks: [],
      },
    ],
    markDefs: [
      {
        _key: "q-mark-vrkfzcl4",
        _type: "questionHighlight",
      },
      {
        _key: "q-mark-a2aa8eoc",
        _type: "questionHighlight",
      },
    ],
  }
]);

const pluginMarkers = ref([]);
const lastPluginEvent = ref(null);
const businessBlankEntries = computed(() => articleData.value.flatMap((block) =>
  Array.isArray(block?.children)
    ? block.children.filter((child) => child?._type === "businessBlankBar")
    : [],
));
const businessBlankKeys = computed(() => businessBlankEntries.value
  .map((entry) => entry._key)
  .filter(Boolean));

// 接收编辑器全量提取的标记数据
const onMarkersUpdate = (markers) => {
  pluginMarkers.value = Array.isArray(markers?.pluginMarkers)
    ? markers.pluginMarkers.filter((marker) => marker?.type === "businessBlankBar")
    : [];
  console.log("提取到的所有题目锚点:", markers);
};
</script>

<style scoped>
.business-toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
}

.business-toolbar button {
  min-height: 32px;
  padding: 0 12px;
  border: 1px solid #c4b5fd;
  border-radius: 6px;
  background: #f5f3ff;
  color: #6d28d9;
  cursor: pointer;
}

.business-toolbar button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.business-plugin-diagnostics {
  display: none;
}
</style>
