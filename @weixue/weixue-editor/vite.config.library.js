import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { readFileSync } from "fs";
import { resolve } from "path";

const isSharedRuntime = (id) =>
  id === "vue" || id.startsWith("vue/") || id.startsWith("@tiptap/");

const publicTypeDeclarations = () => ({
  name: "weixue-public-type-declarations",
  generateBundle() {
    this.emitFile({
      type: "asset",
      fileName: "index.d.ts",
      source: readFileSync(resolve(__dirname, "src/weixue-editor.d.ts"), "utf8"),
    });
    this.emitFile({
      type: "asset",
      fileName: "render.d.ts",
      source: readFileSync(resolve(__dirname, "src/render.d.ts"), "utf8"),
    });
  },
});

export default defineConfig({
  plugins: [vue(), publicTypeDeclarations()],
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
  build: {
    lib: {
      entry: {
        index: resolve(__dirname, "src/weixue-editor.ts"),
        render: resolve(__dirname, "src/render.ts"),
      },
      name: "WeixueEditor",
      formats: ["es"],
    },
    rollupOptions: {
      // 外部插件必须与编辑器共享同一份 Vue/Tiptap/ProseMirror 运行时。
      external: isSharedRuntime,
      output: {
        exports: "named",
        dir: "dist/WeixueEditor",
        chunkFileNames: (chunkInfo) => {
          // 将子包打包 module中
          return "module/[name]-[hash].js";
        },
      },
    },
    cssCodeSplit: false,
    sourcemap: false,
    minify: false,
    chunkSizeWarningLimit: 2000,
  },
});
