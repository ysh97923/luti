# 下拉选词填空（Dropdown Blank）

本文件同时说明下拉空的协议和业务调用方接入方式。下拉空用于在正文中放置由外部题目数据驱动的下拉选词坑位。

## 1. 数据边界

下拉空由两部分数据组成，必须分开保存：

| 数据 | 保存位置 | 说明 |
| --- | --- | --- |
| article | Portable Text 正文 | 只保存下拉空 id 和所在位置 |
| dropdownBlanks | 题目配置 | 按下拉空 id 保存候选项和正确项 |

编辑器不会把候选项写入 v-model，也不把 Tiptap JSON 作为对外持久化格式。

## 2. 基本信息与协议

| 项目 | 值 |
| --- | --- |
| Tiptap 名称 | dropdownBlank |
| Portable Text _type | dropdownBlank |
| 节点类型 | inline atom |
| HTML 标识 | data-type 为 dropdown-blank 的 span |
| 工具栏键 | dropdownBlank |
| 工具栏名称 | 插入下拉框 |

正文对象只保存身份信息：

    { "_type": "dropdownBlank", "id": "dropdown-001" }

外部候选项映射的单项包含 id、text 和 is_right 三个字段。调用方必须保证下拉空 ID 和候选项 ID 唯一；一个下拉空最多一个 is_right 为 true 的候选项。

## 3. 启用编辑器与右侧表单联动

从 WeixueEditor/index.js 导入 WeixueEditor、DropdownBlankClickPayload、DropdownBlankOption、DropdownBlanks 和 WeixueEditorInstance。

在 enabledTools 中加入 dropdownBlank 后，工具栏显示“插入下拉框”。组件会把 defaultTools 与 enabledTools 合并去重（resolveEditorTools），默认保留的 bold、italic 等工具无需重复传入；完整枚举见 README.md 的「工具枚举：defaultTools 与 enabledTools」。

编辑器应监听：

- update:markers：读取 markers.dropdownBlanks，得到正文中全部下拉空。
- click-node：点击下拉空时，收到 type 为 dropdownBlank、带有 id 和 data 的 payload。

宿主侧应维护 activeDropdownBlankId 和候选项 draft。点击节点后，以 payload.id 切换右侧表单；保存时将 draft 中的文本 trim 后写回 dropdownBlanks 的同一 ID 映射项。

更新映射时必须替换引用，保证 NodeView 立即刷新：

    dropdownBlanks.value = {
      ...dropdownBlanks.value,
      [dropdownId]: nextOptions,
    }

更新候选项只刷新节点展示，不修改正文，也不会触发 update:modelValue。

## 4. 特定场景限制只插入一个

下拉空默认不限制数量。若某个业务场景只允许用户插入一个下拉框，应由宿主侧在触发插入前做前置判断，并自行提示用户。

WeixueEditor 和 VirtualWeixueEditor 的组件 ref 都暴露以下方法：

| 方法 | 返回值 | 说明 |
| --- | --- | --- |
| hasDropdownBlank() | boolean | 当前正文中是否已经存在下拉空。 |
| canInsertDropdownBlank() | boolean | 当前是否可以插入新的下拉空；等价于 !hasDropdownBlank()。 |

示例：

    const handleInsertDropdownBlank = () => {
      const editorInstance = editorRef.value

      if (!editorInstance?.canInsertDropdownBlank?.()) {
        window.alert("当前题型只允许插入一个下拉框")
        return
      }

      // 通过 getEditor() 继续走原有插入链路，ID 由宿主侧保证唯一
      const editor = editorInstance.getEditor?.()
      if (!editor) return

      const id = createDropdownBlankId()
      editor.chain().focus().insertDropdownBlank(id).run()
    }

该方法只提供判断能力，不会修改工具栏默认行为，也不会修改 dropdownBlank 命令本身。其他允许多个下拉空的场景可继续直接使用工具栏或 insertDropdownBlank 命令。

## 5. 点击事件与 markers

点击 payload 包含：

    type: dropdownBlank
    id: dropdown-001
    data: 当前候选项数组；没有候选项时为 null

markers.dropdownBlanks 按正文顺序输出下拉空。节点删除后，对应 ID 会从下一次 markers 快照消失。

编辑器不会自动删除外部候选项。调用方可以保留配置以支持撤销，或在保存前根据 markers 清理已不在正文中的映射项。

如需从右侧表单统一删除节点，应通过组件 ref 的 getEditor() 查找 type 为 dropdownBlank、attrs.id 为目标 ID 的节点，再以 deleteRange 删除节点，同时从 dropdownBlanks 中移除该 ID 的映射。

## 6. 保存与回显

保存前调用 editorRef.value.flush()，确保正文防抖更新已输出。接口数据应同时包含：

    article：Portable Text 正文
    dropdownBlanks：外部候选项映射

加载时将两份数据分别恢复给 article 和 dropdownBlanks。VirtualWeixueEditor 使用相同的 props 和事件接口。

## 7. 渲染、答题和原文提取

Vue 渲染器使用 WeixueRenderVue 的 dropdownBlanks prop；HTML 渲染器调用 WeixueRenderHtml(article, { dropdownBlanks })。二者默认都输出 select 元素，并转义 ID、候选项 ID 和文本。

答题端可以通过 data-dropdown-blank-id 委托监听 select 的 change 事件，使用下拉空 ID 和候选项 ID 保存学生作答；不要修改正文。

getEditorOriginContent 和字符统计函数也应接收 dropdownBlanks。它们使用第一个 is_right 为 true 的候选项文本；没有正确项时该下拉空贡献空文本。

可通过 components.types.dropdownBlank 或 options.types.dropdownBlank 覆盖默认渲染。

## 8. 接入检查清单

- enabledTools 已包含 dropdownBlank。
- 正文和 dropdownBlanks 分开保存、一起加载。
- 已监听 click-node，并按 payload.id 切换外部候选项表单。
- 仅允许一个下拉空的特定场景，已在宿主侧调用 canInsertDropdownBlank() 做前置判断。
- 保存选项时替换了 dropdownBlanks 映射引用。
- 每个下拉空最多一个正确项。
- 已监听 update:markers，并明确了正文删除后的配置处理策略。
- 编辑、Vue 渲染、HTML 渲染和原文提取都传入 dropdownBlanks。
