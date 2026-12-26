<template>
  <div class="render-page">
    <h2 class="page-title">WeixueRender 测试页面</h2>

          <!-- 回显工具段可接受的参数 -->
      <div class="tool-enum">
        <div class="tool-enum-row">
          <span class="tool-enum-title">defaultTools（默认保留）</span>
          <code
            v-for="tool in DEFAULT_EDITOR_TOOLS"
            :key="`d-${tool}`"
            class="tool-tag is-default"
            :title="EDITOR_TOOL_LABELS[tool]"
            >{{ tool }}</code
          >
        </div>
        <div class="tool-enum-row">
          <span class="tool-enum-title">enabledTools（其余可选）</span>
          <code
            v-for="tool in ENABLED_EDITOR_TOOLS"
            :key="`e-${tool}`"
            class="tool-tag"
            :title="EDITOR_TOOL_LABELS[tool]"
            >{{ tool }}</code
          >
        </div>
        <div class="tool-enum-row">
          <span class="tool-enum-title">当前生效</span>
          <code
            v-for="tool in defaultTools"
            :key="`cd-${tool}`"
            class="tool-tag is-default"
            >{{ tool }}</code
          >
          <code v-for="tool in enabledTools" :key="`ce-${tool}`" class="tool-tag">{{
            tool
          }}</code>
        </div>
      </div>
    <div class="section">
      <h3 class="section-title">编辑器</h3>
      <WeixueEditor
        v-model="docData"
        :uploadApi="uploadApi"
        :upload-path="uploadPath"
        :upload-handler="myOssUploader"
        :default-tools="defaultTools"
        :enabled-tools="enabledTools"
        @update:markers="changeMarkers"
      />
      <WeixueEditorDist
        v-model="docData"
        :uploadApi="uploadApi"
        style="margin-top: 60px;"
        :upload-path="uploadPath"
        :upload-handler="myOssUploader"
        :default-tools="defaultTools"
        :enabled-tools="enabledTools"
        @update:markers="changeMarkers"
      />

    </div>
    <!-- <div class="section">
      <h3 class="section-title">编辑器dist</h3>
      <WeixueEditorDist v-model="docData" />
    </div> -->

    <div class="section">
      <h3 class="section-title">默认渲染</h3>
      <div class="render-container">
        <WeixueRender v-model="docData" />
      </div>
    </div>

    <!-- <div class="section">
      <h3 class="section-title">dist 默认渲染</h3>
      <div class="render-container">
        <WeixueRenderDist v-model="docData" />
      </div>
    </div> -->

    <div class="section">
      <h3 class="section-title">自定义渲染</h3>
      <div class="render-container">
        <WeixueRender v-model="docData" :components="customComponents" />
      </div>
    </div>

    <div class="section">
      <h3 class="section-title">HTML 渲染</h3>
      <div class="render-container" v-html="renderedHtml"></div>
    </div>

    <div class="section">
      <h3 class="section-title">原始数据</h3>
      <pre class="data-display">{{ docData }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref, h, computed } from "vue";
import WeixueEditor from "../WeixueEditor/NewEditor.vue";
import WeixueEditorDist from "../../dist/WeixueEditor/index.js";
// dist 入口不会自动注入样式，预览打包产物必须显式引入它自己的 style.css
import "../../dist/WeixueEditor/style.css";
import {
  WeixueRenderVue as WeixueRender,
  WeixueRenderHtml,
} from "../WeixueEditor/render";

import { myOssUploader } from "../utils/imageUpload";
import { provideGlobalConfig } from "../WeixueEditor/globalConfig";
import {
  DEFAULT_EDITOR_TOOLS,
  EDITOR_TOOL_LABELS,
  ENABLED_EDITOR_TOOLS,
} from "../WeixueEditor/utils/editorTools";
import docVal from "../mockData/docVal";
// import docVal from "../mockData/docVal3";



// 图片上传配置
const uploadApi = ref("tiku/system/file/get-sign-for-oss-upload"); // 后端签名接口
const uploadPath = ref("articles/images"); // 自定义上传路径

// 全局注入oss信息
provideGlobalConfig({
  uploadHandler: myOssUploader,
  uploadApi: uploadApi.value,
  uploadPath: uploadPath.value,
});

const docData = ref(docVal);
// const docData = ref([]);

// 工具枚举拆成两份：默认保留 + 其余可选
const defaultTools = [...DEFAULT_EDITOR_TOOLS];
const enabledTools = [...ENABLED_EDITOR_TOOLS];

const renderedHtml = computed(() => WeixueRenderHtml(docData.value));

// 自定义渲染配置
const customComponents = {
  types: {
    image: ({ value }) => {
      return h(
        "div",
        {
          style: {
            border: "2px solid #3b82f6",
            padding: "10px",
            borderRadius: "8px",
            margin: "1em 0",
          },
        },
        [
          h("img", {
            src: value.src,
            alt: value.caption || "",
            style: {
              maxWidth: "100%",
              borderRadius: "4px",
            },
          }),
          value.caption &&
            h(
              "p",
              {
                style: {
                  textAlign: "center",
                  marginTop: "8px",
                  color: "#64748b",
                  fontSize: "0.9em",
                },
              },
              value.caption
            ),
        ]
      );
    },
    video: ({ value }) => {
      return h(
        "div",
        {
          style: {
            border: "2px solid #3b82f6",
            padding: "10px",
            borderRadius: "8px",
            margin: "1em 0",
          },
        },
        [
          h("video", {
            src: value.url,
            controls: true,
            style: {
              maxWidth: "100%",
              borderRadius: "4px",
            },
          }),
        ]
      );
    },
    code: ({ value }) => {
      console.log(value, "value");
      return h(
        "div",
        {
          style: {
            backgroundColor: "#1e293b",
            padding: "1em",
            borderRadius: "8px",
            margin: "1em 0",
          },
        },
        [
          h(
            "pre",
            {
              style: {
                color: "#f1f5f9",
                margin: 0,
                fontFamily: "Fira Code, Consolas, monospace",
              },
            },
            value.code
          ),
        ]
      );
    },
  },
  mark: {
    strong: ({ value }) => {
      return h(
        "span",
        {
          style: {
            fontWeight: "bold",
            color: "#3b82f6",
          },
        },
        value
      );
    },
    em: ({ value }) => {
      return h(
        "span",
        {
          style: {
            fontStyle: "italic",
            color: "#8b5cf6",
          },
        },
        value
      );
    },
  },
};

const changeMarkers = (markers) => {
  console.log(markers, "markers");
};
</script>

<style scoped>
.render-page {
  margin: 40px auto;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto,
    "Helvetica Neue", Arial, sans-serif;
  max-width: 1200px;
  padding: 0 20px;
  background-color: #f8fafc;
  min-height: 100vh;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: #0f172a;
  margin-bottom: 32px;
  padding-bottom: 12px;
  border-bottom: 3px solid #3b82f6;
}

.section {
  margin-bottom: 40px;
  background-color: #ffffff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.06);
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid #e2e8f0;
}

.render-container {
  padding: 16px;
  background-color: #fafafa;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  min-height: 60px;
}

.tool-enum {
  margin-top: 12px;
  padding: 12px 16px;
  background-color: #f8fafc;
  border: 1px dashed #cbd5e1;
  border-radius: 8px;
}

.tool-enum-row {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px;

  & + & {
    margin-top: 8px;
  }
}

.tool-enum-title {
  flex: 0 0 190px;
  color: #475569;
  font-size: 13px;
  font-weight: 600;
}

.tool-tag {
  padding: 2px 8px;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  background-color: #eef2ff;
  color: #4338ca;
  font-family: "Fira Code", "Courier New", monospace;
  font-size: 12px;
  line-height: 20px;

  &.is-default {
    background-color: #ecfdf5;
    border-color: #a7f3d0;
    color: #047857;
  }
}

.data-display {
  background-color: #1e293b;
  color: #f1f5f9;
  padding: 20px;
  border-radius: 8px;
  overflow-x: auto;
  font-family: "Fira Code", "Courier New", monospace;
  font-size: 13px;
  line-height: 1.6;
  border: 1px solid #334155;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
}

.data-display::selection {
  background-color: #3b82f6;
  color: #ffffff;
}

/* 全局注入供 WeixueRenderHtml 纯 HTML 渲染使用的 hover 和 selected 样式 */
:deep(.WXE-render-content-option) {
  --wxe-copt-hover-bg: rgba(219, 234, 254, 0.5);
  --wxe-copt-line: #60a5fa;
  --wxe-copt-line-size: 2px;
  --wxe-copt-lane-offset: 0px;
  --wxe-copt-track-space: 5px;
  color: inherit;
  background-color: transparent;
  cursor: pointer;
}
:deep(.WXE-editor-container) {
  overflow: auto;
height: 300px;
}

:deep(.WXE-render-content-option.WXE-content-option-line) {
  display: inline-block;
  position: relative;
  padding-bottom: var(--wxe-copt-track-space);
  line-height: inherit;
  vertical-align: baseline;
  border-radius: 2px;
  background-image: linear-gradient(var(--wxe-copt-line), var(--wxe-copt-line));
  background-repeat: no-repeat;
  background-size: 100% var(--wxe-copt-line-size);
  background-position: 0 calc(100% - var(--wxe-copt-lane-offset) - var(--wxe-copt-line-size));
  box-decoration-break: clone;
  -webkit-box-decoration-break: clone;
  transition: background-color 0.15s ease;
}

:deep(.WXE-render-content-option.is-right) {
  font-weight: 700;
}

:deep(.WXE-render-content-option:hover:not(.is-selected)) {
  background-color: var(--wxe-copt-hover-bg) !important;
}

:deep(.WXE-render-content-option.is-selected) {
  background-color: var(--wxe-copt-hover-bg) !important;
  color: inherit !important;
}

</style>
