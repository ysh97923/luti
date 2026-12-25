# 3A_TR 录题状态（REVIEW DRAFT，待目录确认后同步）

学科：DSE > 必修数学（subject_id=9）。顶层版本：`教图 创新数学【教师资源 英文版】 3A`。
完整两级目录见 `CATALOG.md`（13 模块 / 403 末级文档节点）；范围已由用户于 2026-12-24 确认（录入 ES + Bridging Senior + TSA + DSE2019/2020；排除 ExamPack 12–16、Mock、SuppKit）。

## 复现命令
```
python books/3A_TR/build_sources.py
python scripts/docx_extract.py --manifest books/3A_TR/sources.json
python books/3A_TR/run_export.py
python scripts/parse_3a_tr.py
python scripts/recover_vector_figures.py --book 3A_TR --gallery workspaces/3A_TR/tools/vec_gallery.png
python books/3A_TR/recover_missed_figs.py
python books/3A_TR/remove_bad_vec2.py
python books/3A_TR/fix_remaining_figs.py
python books/3A_TR/fix_manual_crops.py
python scripts/enhance_figures.py --workspace "workspaces/3A_TR" --target-min-edge 360 --max-scale 2.0 --force
python books/3A_TR/refresh_module_items.py
python scripts/audit_dataset.py --workspace workspaces/3A_TR
```
注：`docx_to_pdf.py` 已加 Windows MAX_PATH 短路径暂存回退（ES CoordinateGeometry 10 份）；`docx_extract.py` 已加 `\\?\` 长路径支持；`weixue_builder.py` 新增可选 `answer_figure`（默认 None）及多图按小问分发。

## 结果（2026-12-24）
- 源文件 614（question 403 / solution 187 / answer 24），zip 97 均已解压跳过，skipped 105。
- 原页导出 5035 页（13 模块全部 merged_source.pdf + pages_3x 完整）。
- 题目 5733 / 小题 7492 / 末级 403；single_choice 840、multiple_choice 1、short 4892。
- 配图：原始位图 982 + 矢量补裁 975 + 第二轮保留约 30 + 手裁 27 + FP 答案数轴图 6；enhance 全量 1888 幅无错误。
- 核对台：http://127.0.0.1:5501/?doc=3A_TR_full 可开，三向联动与手裁图渲染已跨模块抽检（WB/FP/QB）。

## 终审门禁（audit_final.log）
全模块：gaps=[]、stubs=0、bad_markers=0、waf_leaks=0、bare_pct_latex=0、unsplit_2col=0、ans_collisions=0、missing_files=0、unused_figs=0、dark_figs=0。
未决（诚实标注，不造假）：
1. empty_sq=6，全部在 PrepWS：1.1 Q4(a)-(d) 图形答案在源 Answers 区整条缺失（源文 1,2,3,5 跳过 4）；4.4 证明题 Q1/Q2 源 PrepWS 无答案区。
2. cue_no_fig=26：20 项表格已在题干文本中（table_in_stem）、6 项泛指 "the solid" 纯文字题（原页已核实无图）。
3. VECTOR_DRAWING_CHECK 残留_flag 项：stem 含矢量图但题干无图形提示语、靠位图/已补裁图覆盖的题（ready_for_sync 仍为 false）。
4. 重复图 WARN 10 组已逐组目视：均为合法共用（QB/WB 税表 38/12 次、圆台/半球示意图），非装饰图标；LessonWS 一张空白 olepreview 已删除引用。
5. 公式：59 个 [[CHECK]] 全为 MathType 方程组，已转 \begin{cases}（全文 179 处），残留真未决 = 0。
6. WB 证明题答案 "(The answer is skipped.)" 为源稿原文，非解析伪造。

## 修复记录（根因→处理）
- ES_COUNT_MISMATCH 系统误报：计数探针未剥 [[IMG]]/[[DRAWING]] 前缀且题干内嵌换行破 $ 锚；已修 parse_3a（首行匹配）与计数，顺带修复 marked 解析器 Q3/Q4 被吞并 bug（+6 题）。
- 答案小问标签错位（QB 源稿 (c) 笔误、TSA 双 (b) 模板行）：realign_ans_parts 按序重对齐，空答案 22→12。
- 标记清洗误杀答案 `15a`（被当分数标记）：strip_mark_tokens 限个位标记。
- 纯图片答案（数轴图形答案）：builder 新增 answer_figure 并按小问分发；FP 矢量数轴答案 6 处按网格手裁注入，Q6(b) 位图归位 sort2。
- 第二轮补裁 'above' 误抓 27 幅（横幅/邻题图）：remove_bad_vec2 删除并删文件，再以网格手裁 27 幅真图回填（manual_gallery.png 验收）。
- per-module items.json 在补裁后过期：refresh_module_items.py 以 full_book 为权威刷新。

## 待决
- 同步前需用户确认 CATALOG.md 目录（已按其先前确认的范围生成）；残留 6 项空答案为源缺失，建议按 REVIEW DRAFT 接受或另行补录后再置 ready_for_sync=true 走 dry-run。

## 干跑结果（2026-12-25，用户已确认目录 + 接受残留）
- 已置 `quality_gate.ready_for_sync=true`（full_book_items / mcp_import，note 注明残留）。
- 干跑：`python -u scripts/sync_to_online.py --book 3A_TR --subject-id 9 --ensure-catalog`（third run，EXIT=0）
  - `[Catalog] cv_id=369, leaves=403, qnum_tags=166`（leaves 与预期 403 一致；题号标签已补齐至第166题）
  - 图片上传 1950/1950（临时 OSS，缓存于 workspaces/3A_TR/sync/uploaded_images.json）
  - `[Plan] online_existing=0 -> updates=0 (reassigned=0), creates=5733, target_total=5733`
  - 未执行 --execute：线上题目写入 0。
- 导入异步坑：整树 chapter_import_tree 提交后数分钟才可见（前两次干跑因读到空树失败）；期间一次单模块测试导入产生重复空节点 `01 Workbook`（id=23898，MCP 无删除工具）。已将 sync_to_online.py 的 chapter_map 改为首个优先，WB 题目挂原节点（23483 起），重复空节点留待后台手动删除。
- 下一步（需另行批准）：`--execute` 正式写入并核验 `[Verified] online == local, missing_map == 0`。

## 全量视觉验收（2026-12-25，41 张联系表逐页目视 1950 幅图）
脚本 `make_all_fig_galleries.py` 生成 tools/allfigs/sheet_01..41（每幅带全局编号与文件名），逐张判定五类缺陷（题干污染/截断/错位/邻题混入/空白残片）：
- 删除垃圾节点 24 文件/22 题（`remove_junk_figs.py`）：空白 graph-paper 底图误作图 5（Bridging S3_11，后以原页裁图回填）、空白 OLE 预览 3、NF 标志 2 题、单 token 公式预览图 13（FP WMF×8、Lesson olepreview×5）、"End" 装饰 1、整页示例误抓 1（lesson 11_01）。
- 第二轮补裁 'above' 误抓 27 幅删除后以网格手裁回填（`fix_manual_crops.py` 27 幅 + `fix_manual_crops2.py` 28 幅），含 ES 三角题灰栏宽裁 8 幅收紧、ES 多图题按 Sol 答案定图对 3 幅、FP 数轴答案 6 幅、Bridging blank-grid/axes 恢复 4 幅、Exam 真图 2 幅；每批均经画廊复验，边缘截断逐轮微调至完整（残留仅个别单字符级碎片，见各脚本头注）。
- 保留判定为合格的宽裁：图完整、可读的 (vec 全题块类) 约数十幅，题干在图内重复但图形清晰，列为可接受瑕疵。
- 终审（audit_final4.log）：gaps/stubs/bad_markers/waf/bare_pct/unsplit_2col/ans_collisions/missing/unused/dark_figs 全 0；empty_sq=6（PrepWS 源缺失，见上）、cue_no_fig=27（表格已在题干 21 项 + 纯文字题 6 项，逐项核实为假警报）。
- 注意：视觉验收后已重新 enhance（1932 幅）并清除 sync 上传缓存（workspaces/3A_TR/sync/uploaded_images.json 已删），`--execute` 时将按当前文件字节重新上传全部图片。
