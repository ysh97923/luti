import type { EditorMediaUploadHandler } from './utils/imageUpload'

// 全局配置管理模块
interface GlobalConfig {
  uploadApi?: string;
  uploadPath?: string;
  audioUploadPath?: string;
  videoUploadPath?: string;
  uploadHandler?: EditorMediaUploadHandler;
}

const GLOBAL_CONFIG_KEY = 'weixue-editor-global-config'

// 提供全局配置（供入口文件调用）
export const provideGlobalConfig = (config: GlobalConfig) => {
  ;(window as any)[GLOBAL_CONFIG_KEY] = config
}

// 获取全局配置
export const getGlobalConfig = (): GlobalConfig => {
  return (window as any)[GLOBAL_CONFIG_KEY] || {}
}
