---
description: Workspace sub-model routing rule (main model chosen by user in Antigravity; external sub-model uses Muse Ember 1.1 via OpenCode API).
---

# 反重力主/子模型分工约定

- **主模型**：由用户在反重力界面自行选择，负责整体规划、核心决策、工具编排与验收汇报。
- **子模型**：统一使用 **Muse Ember 1.1**（`https://opencode.ai/inference/go/openai/v1`），配置保存在本地未追踪文件 `.agents/submodel.local.jsonc`（支持 `"api_keys": [...]` 多账号 Key 池同时启用，模板见 `.agents/submodel.example.jsonc`；`scripts/submodel_client.py` 内置线程安全轮询负载均衡与 429/5xx 自动切 Key 退避）。
- **调用方式**：
  - 反重力内置 `invoke_subagent` 受平台限制仅支持官方 Gemini 模型，无法直接路由至第三方 OpenAI 兼容端点；
  - 因此，凡需将子任务（如批量文本提取、校对、总结、结构化抽取、脚本辅助推理、单题初审等）交给子模型 `muse-ember-1.1` 执行时，统一通过 `python scripts/submodel_client.py`（CLI 或 `from scripts.submodel_client import call_submodel`）调用，而非用内置 `invoke_subagent` 替代；
  - 严禁将 `.agents/submodel.local.jsonc` 中的真实 API Key 提交至 Git 或打印到日志/回复中。
