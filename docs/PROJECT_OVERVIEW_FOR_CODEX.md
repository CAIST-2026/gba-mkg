# GBA-MKG 项目总览（Codex 交接说明）

最后更新：2026-12-05 23:35 GMT+8  
项目根目录：`/Users/syx/Desktop/scientific data`  
目标期刊/数据类型：*Scientific Data* Data Descriptor  
项目简称：GBA-MKG（Guangdong-Hong Kong-Macao Greater Bay Area Multilingual Knowledge Graph）

---

## 1. 项目一句话说明

GBA-MKG 是一个面向粤港澳大湾区 11 市的多语言知识图谱数据集项目，覆盖 ZH、EN、PT、YUE 四种语言视图；项目强调真实采集、逐源许可、完整溯源、可复现脚本、实体对齐审计和严格的“不伪造”原则。

当前项目已经完成数据采集、多语言扩展、候选池审计、benchmark 构建、双模型 LLM 辅助实体对齐、四语言 RDF/Turtle 拆分、论文用小规模一对一示例数据集和两个网页工具。人工验证尚未进行，人工 Gold Standard 尚未生成。

---

## 2. 对 Codex 最重要的红线

任何后续修改都必须遵守：

1. **不得编造实体、翻译、关系、来源或实验结果。**
2. **不得把繁体中文当作粤语。** `label_yue` 是数据槽位，不代表人工验证粤语。
3. **不得把 Jyutping 当作粤语译名。** Jyutping 只是读音转写。
4. **不得把 Stage 4 双模型结果称为人工标注或人工 Gold Standard。**
5. **不得把模型间 Cohen's Kappa 说成人工标注者一致性。**
6. **不得在没有真实人工参与时填写人工字段、计算人工一致性或声称人工验证完成。**
7. **不得覆盖既有版本目录。** 新工作应建立新版本目录或在明确输出目录中生成。
8. **不得修改只读输入。** `GBA-MKG_v3_5_stage3_5/` 已作为 Stage 4 输入并设置只读。
9. **所有输出必须保留溯源。** 至少包括 source_id、source_url、retrieved_date、license、snapshot、SHA-256。
10. **任何“Silver Standard”只能称为 LLM-assisted Silver Standard，不能升级为 Gold Standard。**

---

## 3. 语言与范围

### 3.1 四种语言

| 代码 | 含义 | 重要说明 |
|---|---|---|
| `zh` | 中文 | 包含简体与繁体来源标签，取决于源数据 |
| `en` | 英文 | 主要由 Wikidata 与香港官方双语数据提供 |
| `pt` | 葡萄牙语 | 主要来自 Wikidata 与澳门官方来源 |
| `yue` | 粤语槽位 | 当前多为繁体汉字形式，未人工验证，不能等同粤语译名 |

### 3.2 地理范围

粤港澳大湾区 11 市，包括广州、深圳、珠海、佛山、惠州、东莞、中山、江门、肇庆，以及中国香港、中国澳门。

---

## 4. 阶段与版本目录

### 4.1 `GBA-MKG/`

Stage 1 与 Stage 2 初始版本。

关键内容：

- `source_inventory.csv`：来源审计表。
- `reports/source_audit.md`：来源访问可行性报告。
- `documentation/licensing_report.md`：按命名图分许可策略。
- `collection_manifest.csv`：79 行原始采集 manifest，SHA-256 全部通过。
- `scripts/data_collection/collect_wikidata_gba.py`：Wikidata 两阶段 SPARQL 采集。
- `scripts/data_collection/collect_wikidata_hk_refix.py`：香港 QID 漏采修复，加入确定性分页。
- `ontology/gba_ontology.owl`、`ontology/gba_shapes.ttl`：本体与 SHACL。
- `scripts/graph_construction/build_kg.py`：初始 RDF 图谱构建。
- `scripts/quality_validation/validate_dataset.py`：13 项质量校验。

初始规模曾为 5,634 实体、94,562 三元组。

### 4.2 `GBA-MKG_backup_stage2_5_20261204/`

Stage 2.5 之前的备份，禁止覆盖。

### 4.3 `GBA-MKG_v2_5_stage2_5/`

Stage 2.5 多语言数据扩展与质量改进。

关键内容：

- `scripts/data_collection/collect_macao_v25.py`：澳门旅游局餐厅、酒吧、酒店官方四语数据。
- `scripts/data_collection/collect_hongkong_v25.py`：香港食环署、餐厅牌照、学校等官方双语数据。
- `scripts/data_cleaning/integrate_v25.py`：整合 Wikidata、澳门、香港来源。
- `scripts/graph_construction/build_kg_v25.py`：构建 25,221 个实体、344,684 条三元组。
- `processed_data/multilingual_coverage.csv`：语言覆盖统计。
- `processed_data/language_evidence.csv`：语言证据分类。
- `processed_data/excluded_entities_v25.csv`：42 个无权威标签实体被排除。

Stage 2.5 整合后共有 25,263 个实体记录；纳入 KG 的为 25,221 个。

### 4.4 `GBA-MKG_v3_stage3/`

Stage 3 跨语言实体对齐 benchmark 初版。

关键内容：

- `scripts/entity_resolution/audit_existing_candidates.py`：审计 124 个继承候选。
- `scripts/entity_resolution/generate_candidates_v3.py`：扩展候选生成，最终 2,993 对。
- `scripts/entity_resolution/build_benchmark_materials.py`：建立 240 对标注样本和 train/validation/test 划分。
- `benchmark/annotation_guidelines.md`：Stage 3 标注指南。
- 人工标注字段全部留空。

使用 union-find 进行实体级连通分量划分，防止泄漏。

### 4.5 `GBA-MKG_v3_5_stage3_5/`

Stage 3.5 候选池质量修复与标注准备。当前 Stage 4 的只读输入。

关键内容：

- `scripts/entity_resolution/audit_candidate_pool_v35.py`：全量审计 2,993 候选。
- `scripts/data_collection/collect_nondining_v35.py`：非餐饮官方来源扩展。
- `scripts/data_collection/fix_chsc_alignment_v35.py`：修复香港小学三语 CSV 对齐问题。
- `scripts/entity_resolution/build_candidate_pool_v35.py`：统一候选池扩展至 3,238 对。
- `scripts/entity_resolution/build_revised_annotation_set_v35.py`：生成 Pilot 60 与 Revised 240。
- `benchmark/annotation_guidelines_v2.md`：Stage 3.5 标注指南。
- `processed_data/entity_universe_v35.csv`：28,122 个实体。
- `SHA256SUMS.txt`：Stage 3.5 输出校验清单。

v3.5 语言覆盖（以 `entity_universe_v35.csv` 为准）：

| 语言槽位 | 实体数 |
|---|---:|
| zh | 26,755 |
| en | 26,866 |
| pt | 2,119 |
| yue | 1,699 |
| 四语非空 | 40 |
| 0 种语言 | 42 |
| 1 种语言 | 307 |
| 2 种语言 | 26,227 |
| 3 种语言 | 1,506 |
| 4 种语言 | 40 |

### 4.6 `GBA-MKG_v4_stage4_llm_annotation/`

Stage 4 双模型 LLM 辅助实体对齐。

关键结论：

- 输入：`GBA-MKG_v3_5_stage3_5/`，241 个文件 SHA-256 已记录于 `audit/input_sha256.json`。
- 正式样本：240 对。
- Model A：`hy4-preview`。
- Model B：`codewise-navi-v1-2-taco`。
- 接口：WorkBuddy subagent，HTTP-less，temperature 不可控/不暴露。
- 两模型各完成 240 对，0 个结构校验错误。
- 原始响应按对保存，包含 request_id、pair_id、model_id。
- 观察一致率：72.08%。
- Cohen's Kappa（模型间）：0.6047。
- Kappa 95% CI：[0.5391, 0.6716]。
- 分歧：67 对。
- Silver 候选：164 对。
- 需要人工复核：76 对。
- 人工抽检样本：40 对，全部 PENDING。
- 未配置第三裁决模型。
- 未生成人工 Gold Standard。

重要文件：

- `stage4_final_report.md`
- `model_agreement_report.md`
- `llm_assisted_annotation_v1.csv`
- `llm_assisted_silver_standard_v1.csv`
- `model_disagreement.csv`
- `human_review_required.csv`
- `human_audit_sampling.csv`
- `human_audit_status.md`
- `SHA256SUMS.txt`
- `tools/human_review_tool/human_review_tool.html`：离线人工复核工具。

人工复核网页工具：

- 内置 76 对复核案例。
- 支持本地草稿自动保存、CSV 导出。
- 不自动写入人工结论。
- 不修改原始 `human_review_required.csv`。

### 4.7 `GBA-MKG_v5_multilingual_rdf/`

四语言 RDF/Turtle 数据集与论文示例。

#### 4.7.1 全量四语言 RDF

文件：

| 文件 | 实体数 | 三元组数 |
|---|---:|---:|
| `rdf/gba_kg_zh.ttl` | 26,755 | 476,167 |
| `rdf/gba_kg_en.ttl` | 26,866 | 481,280 |
| `rdf/gba_kg_pt.ttl` | 2,119 | 36,710 |
| `rdf/gba_kg_yue.ttl` | 1,699 | 36,876 |
| `rdf/gba_entity_alignments.ttl` | — | — |

实体对照文件包含：

- 30,985 条同源跨语言 `owl:sameAs` 链接。
- 207 条 Stage 4 Silver MATCH 的语言级 `skos:exactMatch` 链接。
- Stage 4 Silver 链接均标注 `gba:notHumanGold true`。

语言图使用语言专属 URI，例如：

- `urn:gba-mkg:lang:zh:entity:...`
- `urn:gba-mkg:lang:en:entity:...`
- `urn:gba-mkg:lang:pt:entity:...`
- `urn:gba-mkg:lang:yue:entity:...`

#### 4.7.2 论文用小规模一对一示例

目录：`paper_demo/`

- 每种语言 12 个实体。
- 4 个语言图。
- 12 个实体组。
- 每组 4 个语言实体 URI。
- 对照文件含 72 条 `owl:sameAs`，严格 `1:1:1:1`。
- 合并包 `paper_demo_bundle.ttl` 共 908 条三元组。

文件：

- `paper_demo/rdf/paper_kg_zh.ttl`
- `paper_demo/rdf/paper_kg_en.ttl`
- `paper_demo/rdf/paper_kg_pt.ttl`
- `paper_demo/rdf/paper_kg_yue.ttl`
- `paper_demo/rdf/paper_entity_alignments_one_to_one.ttl`
- `paper_demo/rdf/paper_demo_bundle.ttl`

#### 4.7.3 RDF 可视化网页工具

文件：`tools/rdf_visualizer/rdf_visualizer.html`

特性：

- 本地离线运行。
- D3 与 N3 已本地化，不依赖外网。
- 支持导入单个或多个 `.ttl` 文件。
- 内置“加载论文示例”。
- 支持力导向图、缩放、拖拽、节点/边详情。
- 支持按连接数或类型着色。
- 默认排除 `rdf:type` 中心节点，避免视图被类节点和 FEHD 公厕实体刷屏。
- 支持导出当前子图为 Turtle。
- 支持一键保存 SVG 矢量图，用于论文插图。

---

## 5. 核心数据与技术概念

### 5.1 数据采集

- Wikidata SPARQL 两阶段查询：先查实体，再批量查标签。
- POST 失败后改用 GET。
- 使用 `ORDER BY ?item` 确定性分页。
- 香港 CSDI `file-api` GeoJSON 导出。
- HK DATA.GOV.HK CKAN API。
- 澳门 `api.data.gov.mo/datadir/detail/<id>` 与 `downloadSingleFile`。
- 广东开放平台仅作参考来源，未作为主要批量实体来源。

### 5.2 官方标识符

- Wikidata QID。
- 香港 `mapID`、`LICNO`、学校 `Record ID`。
- 澳门 `s_code`、`FILE_REF`。
- 所有 ID 只作为证据，不自动当作身份确认。

### 5.3 实体解析

- 候选生成不等于实体判断。
- 证据分级：Stage 3.5 为 G1–G8；Stage 4 为 E3–E0。
- 短通用词风险：Victoria、Amigo、Central、Park、Hotel、Restaurant 等。
- 冲突类型：one-to-many、many-to-one、many-to-many。
- 使用实体级连通分量划分 train/validation/test，避免泄漏。

### 5.4 Stage 4 标签体系

| 标签 | 含义 |
|---|---|
| `MATCH` | 同一现实实体 |
| `NON_MATCH` | 不同现实实体 |
| `RELATED` | 有关联但非同一实体 |
| `UNCERTAIN` | 证据不足或矛盾 |

| 证据等级 | 含义 |
|---|---|
| `E3` | 直接身份证据 |
| `E2` | 多个独立一致证据 |
| `E1` | 部分间接证据 |
| `E0` | 证据不足或矛盾 |

### 5.5 RDF / 语义网

- RDF / Turtle / JSON-LD / N-Triples。
- OWL 本体。
- SHACL shapes。
- SKOS labels。
- PROV-O provenance。
- 每源许可，不是全库统一许可。

---

## 6. 当前状态

| 事项 | 状态 |
|---|---|
| Stage 1 来源与许可审计 | 完成 |
| Stage 2 / 2.5 数据采集与多语扩展 | 完成 |
| Stage 3 / 3.5 benchmark 与候选池修复 | 完成 |
| Stage 4 双模型辅助标注 | 完成 |
| Stage 4 Silver Standard | 已生成，164 条候选 |
| Stage 4 人工复核 | PENDING |
| Stage 4 第三模型裁决 | 未执行，未配置 |
| Stage 4 人工 Gold Standard | 未生成 |
| v5 四语言 RDF | 已生成并验证 |
| 论文用一对一 RDF 示例 | 已生成并验证 |
| RDF 可视化网页工具 | 已完成，带 SVG 导出 |
| Stage 5 投稿打包 | 未开始 |

---

## 7. 已知风险与注意事项

1. **人工验证空白是最大缺口。** 当前所有人工字段必须保持空，除非真实人工参与。
2. **Stage 4 模型标签策略不对称。** Model A 更倾向 `UNCERTAIN`，Model B 更倾向 `RELATED`；Kappa 受此影响。
3. **YUE 图不是人工验证粤语。** 只有 1,699 个源数据 yue 槽位实体，且多数是繁体汉字形式。
4. **四语覆盖很低。** v3.5 中四语非空实体只有 40 个。
5. **FEHD 公厕数据是真实官方数据。** 在 ZH/EN 图中 835 个公厕实体，占中文图 3.12%、英文图 3.11%，不是数据错误；早期可视化“刷屏”是 rdf:type 中心节点抽样造成的，已在工具中修复。
6. **Stage 4 Silver 不能自动升级为 Gold。** 必须经过真实人工复核与裁决。
7. **所有版本目录应视为快照。** 需要修改时创建新版本或在明确工具输出目录中生成，不要覆盖历史结果。

---

## 8. Codex 推荐工作方式

如果后续要求继续执行任务，建议按以下顺序理解与操作：

1. 先确认用户是否明确授权进入新阶段，尤其涉及人工标注、Gold Standard 或发布。
2. 读取对应阶段的最终报告：
   - `GBA-MKG_v4_stage4_llm_annotation/stage4_final_report.md`
   - `GBA-MKG_v5_multilingual_rdf/reports/rdf_build_report.md`
   - `GBA-MKG_v5_multilingual_rdf/paper_demo/reports/paper_demo_report.md`
   - `GBA-MKG_v4_stage4_llm_annotation/reports/current_status_brief_2026-12-05.md`
3. 如需修改数据，先检查 SHA-256 清单，确认是否改变了只读输入。
4. 生成新输出时使用新目录或明确的 `reports/`、`tools/`、`annotations/` 子目录。
5. 任何统计数字必须从真实文件重新计算，不要依赖记忆。
6. 对 Stage 4 结果始终使用“LLM-assisted Silver Standard”措辞。
7. 对人工字段只生成空模板，不代填。
8. 对论文图使用 `paper_demo/` 小规模一对一数据集，不要把全量 RDF 图直接塞进论文图。
9. 需要导出论文图时，使用 RDF 可视化工具的“保存 SVG 矢量图”按钮。
10. 完成后更新 SHA-256 清单和工作日志。

---

## 9. 关键文件快速索引

| 用途 | 文件 |
|---|---|
| Stage 4 最终报告 | `GBA-MKG_v4_stage4_llm_annotation/stage4_final_report.md` |
| Stage 4 当前简报 | `GBA-MKG_v4_stage4_llm_annotation/reports/current_status_brief_2026-12-05.md` |
| Stage 4 Silver Standard | `GBA-MKG_v4_stage4_llm_annotation/llm_assisted_silver_standard_v1.csv` |
| 人工复核清单 | `GBA-MKG_v4_stage4_llm_annotation/human_review_required.csv` |
| 人工复核工具 | `GBA-MKG_v4_stage4_llm_annotation/tools/human_review_tool/human_review_tool.html` |
| 四语言 RDF 构建报告 | `GBA-MKG_v5_multilingual_rdf/reports/rdf_build_report.md` |
| 四语言 RDF 验证报告 | `GBA-MKG_v5_multilingual_rdf/reports/rdf_validation_report.md` |
| 四语言 RDF manifest | `GBA-MKG_v5_multilingual_rdf/dataset_manifest.json` |
| 论文示例说明 | `GBA-MKG_v5_multilingual_rdf/paper_demo/reports/paper_demo_report.md` |
| 论文示例合并包 | `GBA-MKG_v5_multilingual_rdf/paper_demo/rdf/paper_demo_bundle.ttl` |
| RDF 可视化工具 | `GBA-MKG_v5_multilingual_rdf/tools/rdf_visualizer/rdf_visualizer.html` |
| 投稿模板目录 | `sn-article-template/` |

---

## 10. 给 Codex 的最终提示

这个项目最重要的不是“看起来完整”，而是**每一条结论都能追到真实文件、真实来源和真实脚本**。如果用户要求生成新数据、新结果或论文表述，优先选择保守、可审计、可复现的做法。宁可保留 `UNCERTAIN` 或 `PENDING`，也不要制造错误的 `MATCH`、人工标签或 Gold Standard。
