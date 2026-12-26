import WeixueEditor from "./editor/WeixueEditor.vue";

// 插件安装器，支持 Vue.use 或 createApp().use
const weixueEditorPlugin = {
  install(app, options = {}) {
    app.component("WeixueEditor", WeixueEditor);
  },
};

// 默认导出插件，同时导出组件以便按需导入
// export { WeixueEditor };
// export { WeixueEditor as default };
export default weixueEditorPlugin;
export { WeixueEditor };

// 占位版本，打包时可替换为真实版本号
export const version = "__WEIXUE_EDITOR_VERSION__";
