# 安装教程：把威学题目解析插件装进你的 DSH

面向第一次在自己电脑上安装的同事。装完后，你的 DSH 里会多出一组 `weixue_*` 工具（PDF 渲染、OCR 检查、配图裁剪、行表与单元、对账合并等），可以把本地 PDF 解析成结构化题目。上手操作见 [DETAIL.md](DETAIL.md) 的「快速上手」一节。

## DSH 快速安装说明（给正在阅读本文件的 DSH agent）

如果你正在一个 DSH 会话里读到本文件、且用户想在当前机器安装，按下面顺序执行，不要跳步、不要换顺序：

1. **定位两个解压目录**：主插件包解压后是 `weixue-question/`，preset 包是 `weixue-question-preset/`。用户若只给了 `.tgz` 文件，先解压到用户指定位置（路径不确定就向用户要绝对路径，不要猜）。两个目录都要保留原位，不要删除或改名。
2. **先在插件目录里装依赖（不可跳过）**：`install_bundle` 对本地目录只是把目录登记为 `link:` 软链，**不会**安装主插件的 npm 依赖；只跑 `install_bundle` 的话，`weixue_*` 工具能出现，但一渲染 PDF 就会报 LiteParse/sharp 不可用。所以先进入 `weixue-question/` 目录执行 `pnpm install`（没有 `pnpm` 就用 `npm install`），等它下载完成（约一两分钟，需能访问 npm 仓库）。这是往插件目录里装，不是改 DSH profile，不要用别的方式绕。装完当场验证：确认该目录下存在 `node_modules/@llamaindex/liteparse`、`node_modules/@techstark/opencv-js`、`node_modules/sharp` 三个目录（不存在就是没装好，停下排查，不要继续往下走还声称成功）。preset 包没有 npm 依赖，无需这一步。
3. **先装主插件**：依赖装好后再调用 `plugin_manager` 的 `install_bundle`，`target` 传 `weixue-question` 目录的绝对路径（需用户批准 Full access）。
4. **再装 preset**：对 `weixue-question-preset` 目录重复 `install_bundle`。顺序不可颠倒，不要只装 preset 包。
5. **收尾交代**：告诉用户新开会话并选择「威学题目解析」preset（旧会话不会自动获得工具）；全局行被停用是预期行为。
6. **验证**（在新会话里做）：确认 `weixue_*` 工具出现，并确认插件目录下的三个依赖目录还在（工具能出现不代表依赖装好了，依赖是第一次渲染/裁图时才懒加载的）；可选跑 `weixue_project status` 看 `capabilities.decision`——未配 token 时 `configured: false`，这时创建项目会被拦下并提示先处理；按下面「第三步」在插件页保存令牌后立即生效，不用重启，重新创建即可。条件允许时让用户拿一份小 PDF 实际渲染一次，能渲染才算依赖这关真的过了。
7. **失败处理**：报错先把原文要点转告用户；下载类失败基本是网络/仓库问题，不要改 profile 的 `package.json` / `cordis.patch.yml` 手工绕过，装不到就停下说明原因；不要把任何 token 写进仓库文件或插件配置明文段。特别提醒：已经只跑过 `install_bundle`、后来才发现缺依赖的用户，不用卸载重装，补跑第 2 步在插件目录执行 `pnpm install` 即可，随后重跑渲染或新开会话验证（失败不缓存，不用重启 DSH）。

## 装之前要知道的三件事

1. 渲染、裁图、精修用的原生组件（LiteParse、sharp、OpenCV WASM）需要先在插件解压目录里执行一次 `pnpm install` 才会下载落地（这一步不做，装完插件也用不了），且会按你的操作系统（macOS / Windows / Linux）自动选对应的预编译包，不要自己另找同名软件混装。只执行 `install_bundle` 不等于装了依赖，细节见第一步。
2. **首次安装需要能访问 npm 仓库**：执行 `pnpm install` 时会自动下载上述组件，耗时一两分钟，属正常现象。公司内网/离线电脑装不上时，先找 IT 确认 npm 镜像可用，办法见文末「常见问题」。
3. **解压目录要留着**：安装是按目录登记的，解压出来的文件夹不能删、不能改名，建议放到固定位置长期保留（例如 `D:\weixue-question` 或 `~/weixue-question`）。

你需要准备的只有：已经装好 DSH 并能正常打开会话；拿到的两个包文件（`主插件包` + `preset 包`，两个都要装，是一套安装）。

## 第一步：解压

任选一个终端执行（Windows 10 以上自带 `tar`，也可以在资源管理器里右键解压）：

```bash
tar -xzf weixue-question-0.1.10.tgz
```

解压后得到 `weixue-question/` 目录（preset 包解压后是 `weixue-question-preset/`，两个包目录名不同、不会撞在一起），里面有 `package.json`、`index.js`、`lib/`、`skill/` 等。记住这两个目录的**绝对路径**，下一步要用；建议解压到好记的位置长期保留，例如：

- macOS / Linux：`~/weixue-question` 与 `~/weixue-question-preset`
- Windows：`D:\weixue-question` 与 `D:\weixue-question-preset`

解压完先装插件依赖（**不可跳过**）：渲染要用的 LiteParse、裁图要用的 sharp、精修要用的 OpenCV 不会随下一步的 `install_bundle` 自动安装——对本地目录安装时，DSH 只是把解压目录软链登记进来，包里又不带 `node_modules`，所以如果不先做这一步，插件工具都能出现、但一渲染 PDF 就会报 `LiteParse 不可用(@llamaindex/liteparse 未安装或平台包缺失)`，裁图和精修同理。进入主插件目录执行一次安装即可（preset 包没有 npm 依赖，不用装）：

```bash
cd ~/weixue-question          # Windows 改成你的解压目录，如 D:\weixue-question
pnpm install                   # 没有 pnpm 就用 npm install 代替
```

装完验证三个依赖目录都在，缺少任何一个都说明这一步没装好，先排查网络/仓库再往下：

```bash
ls node_modules/@llamaindex/liteparse node_modules/@techstark/opencv-js node_modules/sharp
node -e "import('@llamaindex/liteparse').then(m=>console.log(typeof (m.LiteParse??m.default)))"
# 能列出三个目录、且输出 function 就 OK
```

## 第二步：安装到 DSH（二选一）

### 方式 A：在 DSH 会话里安装（推荐）

新开一个 DSH 会话（需要允许 Full access 的批准弹窗，因为它要改你的 DSH 配置），对 agent 说：

> 用 plugin_manager 的 install_bundle 安装这个目录：`<weixue-question 目录的绝对路径>`

等它报告安装完成。提醒：如果 agent 是照本文件开头的流程装的，它会先在插件目录里跑完 `pnpm install` 再调用 `install_bundle`，这是预期行为、不用干预；如果它是直接报告装完了，你要回头确认第一步的依赖安装确实做过（可查插件目录下 `node_modules` 是否存在）。

### 方式 B：在界面里安装

打开 DSH 的「Plugins」页面，选「Add plugin / 添加插件」，对解压后的 `weixue-question` 目录装一遍（preset 包同法再装一遍，顺序见下一节）。界面安装同样不会自动下载插件依赖，务必先完成第一步在插件目录里执行 `pnpm install` 并验证三个依赖目录存在，再点安装。

两种方式等价。安装完成后，在 Plugins 列表里确认能看到 `weixue-parse` 一行且处于启用状态；看不到说明这一步没成功，回头检查路径是否指到了含 `package.json` 的那一层目录。注意：这一行出现且启用，只能说明插件被登记了，不代表依赖装好了——依赖缺失时工具照样能出现，要靠第四步的渲染冒烟来确认。

## 接着装 preset 包：让工具只出现在专用模式里

主插件和 preset 包是一套安装，两个都要装。preset 包的作用是：把全局那一行停用，改为仅在一个叫「威学题目解析」的专用 preset（代理模式）里加载，这样 `weixue_*` 工具不会出现在其他会话里。安装顺序是先主插件、后 preset（不要反过来，也不要只装 preset 包——它依赖主插件存在）：

1. 解压 `weixue-question-preset-0.1.10.tgz`，同样保留目录；
2. `install_bundle` 指向它的 `weixue-question-preset` 目录；
3. 之后新开会话时选择「威学题目解析」preset，工具就在。

装好后全局行被停用是预期行为，不是故障。

## 第三步：配置决策模型 token（建议，缺了也能用）

插件有个可选的决策模型能力（配图成品确认、卷型侦查等），没有 token 时自动回落为子代理判断，解析流程不受影响。有 token 则在凭据文件里加一行，**所有平台通用且不用重启**：

- Windows：`%USERPROFILE%\.dsh\.credentials.yaml`
- macOS / Linux：`~/.dsh/.credentials.yaml`

```yaml
version: 1
refs:
  WEIXUE_ADMIN_AUTH: <找管理员要到的 token>
```

macOS/Linux 上把文件权限收紧为仅你可读：`chmod 600 ~/.dsh/.credentials.yaml`（DSH 会拒绝权限过宽的凭据文件）。也可以用环境变量 `WEIXUE_ADMIN_AUTH`，但它必须是 DSH **启动之前**就存在的（设完要完全退出并重启 DSH），不如凭据文件方便。取值优先级、失效排查等细节见 [DETAIL.md](DETAIL.md) 的「配决策模型 token」一节。

## 第四步：验证装好了

1. **先确认依赖在插件目录里**（最容易漏的一步）：进入第一步解压的 `weixue-question/` 目录，确认 `node_modules/@llamaindex/liteparse`、`node_modules/@techstark/opencv-js`、`node_modules/sharp` 三个目录都存在。再跑一次 `node -e "import('@llamaindex/liteparse').then(m=>console.log(typeof (m.LiteParse??m.default)))"`，输出 `function` 才算 LiteParse 真能加载（Windows PowerShell 下可用 `Test-Path node_modules/@llamaindex/liteparse` 逐个确认目录在）。缺哪个就回第一步在该目录重新执行 `pnpm install`，不用卸载插件。
2. **新开一个会话**（安装前开着的旧会话不会自动拿到新工具）。
3. 当前会话选的是「威学题目解析」preset（工具只在该 preset 里加载），且工具列表里有 `weixue_project`、`weixue_ocr_plan`、`weixue_lines`、`weixue_merge` 等以 `weixue_` 开头的工具。
4. 拿一份小 PDF 冒烟一次（这一步别省）：对 agent 说「加载 weixue-document-parse 技能，把这个 PDF 建个项目并渲染页图」——能顺利渲染才说明 LiteParse 等原生组件都装对了。工具能出现而渲染报错，正是依赖没装的典型症状，别只看工具列表就判定装好。
5. token 是否生效看 `weixue_project status` 返回里的 `capabilities.decision`：`configured: true` 且 `source` 为 `file`（凭据文件）或 `env`（环境变量）即 OK。

## 升级与重装

收到新版包后：把新包解压覆盖到**同一个目录**（保持路径不变），先在该目录重新执行一次 `pnpm install`（新版可能调整了依赖版本，旧 `node_modules` 不自动更新），再跑一次 `install_bundle` 即可，不需要先卸载。只重跑 `install_bundle` 不会补齐或更新依赖。长期不用或想彻底移除时，在「Plugins」里停用或移除 `weixue-parse` 那一行；解压目录随后再删。

## 常见问题

- **安装时报下载失败 / 卡很久**：多为网络访问不了 npm 仓库。换网络或让 IT 配好镜像后重试；离线环境需要 IT 预先把依赖预热到本机 pnpm store。
- **装完看不到 `weixue_*` 工具**：① 没新开会话；② 会话没选「威学题目解析」preset（工具只在该 preset 里加载）；③ preset 包没装、或 Plugins 列表里对应行被停用——逐项对照排查。
- **token 写了不生效**：确认写在 `refs:` 段下而不是 `records:` 段；环境变量方式必须重启 DSH；以 `capabilities.decision.source` 的实际值为准。
- **工具都在、能建项目，但渲染报 `LiteParse 不可用(@llamaindex/liteparse 未安装或平台包缺失)`、裁图报 sharp 不可用或找不到裁剪引擎**：这是依赖没装的典型症状——只跑了 `install_bundle`，它对本地目录只是软链登记，不会下载插件依赖。处理办法：进入解压的 `weixue-question/` 目录执行 `pnpm install`（没有 `pnpm` 就用 `npm install`），确认 `node_modules/@llamaindex/liteparse`、`node_modules/@techstark/opencv-js`、`node_modules/sharp` 三个目录都在，再重跑渲染（失败不会被缓存，不用重启 DSH；稳妥起见可新开会话）。**反复重新 `install_bundle` 不会补齐依赖**，不要在这一层打转。如果 `pnpm install` 本身失败或装完仍缺对应平台的包，先按上一条排查 npm 仓库访问（公司内网先找 IT 确认镜像）；个别杀毒软件会拦截新下载的原生库文件，把插件解压目录（和 DSH profile 目录）加入白名单后再重试。
- **路径报错 / 找不到文件**：`install_bundle` 必须指到含 `package.json` 的那一层（解压目录本身：主包 `weixue-question`、preset 包 `weixue-question-preset`），且该目录需保留原位。

安装遇到不在上表中的报错，把报错原文（注意不要贴出 token）发给发你包的同事即可。
