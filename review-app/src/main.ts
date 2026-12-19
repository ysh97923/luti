import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import { WeixueEditor } from '@weixue/weixue-editor/dist/WeixueEditor/index'
import { WeixueRenderVue } from '@weixue/weixue-editor/dist/WeixueEditor/render'
import '@weixue/weixue-editor/dist/WeixueEditor/style.css'
import App from './App.vue'
import './style.css'

const app = createApp(App)

app.use(ElementPlus)
for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

// Local offline preview handler for image uploads inside WeixueEditor
WeixueEditor.install(app, {
  uploadHandler: async (file: File) => {
    return await new Promise((resolve, reject) => {
      const reader = new FileReader()
      reader.onload = () => resolve({ url: String(reader.result), asset: { _type: 'reference', _ref: 'local-pending' } })
      reader.onerror = reject
      reader.readAsDataURL(file)
    })
  },
})

app.component('WeixueRenderVue', WeixueRenderVue)

app.mount('#app')
