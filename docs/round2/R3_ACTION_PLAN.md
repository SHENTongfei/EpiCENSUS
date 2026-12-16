# R3 追加 minor comments — 改法方案（准备就绪，待你拍板执行）

> 状态（2026-12-13 更新）：**所有项均已自己实算完毕，无"缺数据"项**。此前"没有数据"是漏查本机 `C:/EpiPrev/data/`（1.5GB+ 六塔嵌入+标签+脚本）。HGB margin CI、calibration sweep 都已严格复算（非近似）。3 条意见：1 条审稿人数字全错（礼貌澄清）、1 条全部用实算数字回答、1 条审稿人完全正确（已改）。
>
> **实算硬数字**：HGB-emb 复现 VRC2 0.889768（论文 0.8898，差 0.00003）/MyImm 0.852647（0.8526，差 0.00005）；margin VRC2 +0.002258 p=0.388 CI[−0.0029,0.0074]（不显著）、MyImm +0.005831 p=0.001 CI[0.0023,0.0093]（显著）。P3 sweep 10/20/30/40%：VRC2 P3 0.8674/0.8885/0.8913/0.8959（Δ≈+0.005~0.006）、MyImm 0.8454/0.8580/0.8611/0.8647（Δ≈−0.005）。**关键修订**：回复信 line 70 那句"advantage most evident at small calibration budgets and narrows as fraction increases"与实算冲突（Δ 不收窄、MyImm 全程为负），必须据实改写为"AUROC increases with calibration size for both; the P3–scratch difference remains small and does not show consistent narrowing"。
> 数据源：GitHub `results/` + 本地 npz 实算；脚本 `_review3_data/calc_all.py`，结果 `_review3_data/calc_results.json`。
> 这是**提交后追加的第二轮 minor comments**（12-12 已提交），需在 Frontiers 系统再回一次。

---

## 0. 一眼看清：三条意见的处置

| # | 意见 | 审稿人对错 | 处置 |
|---|---|---|---|
| 1 | EF@10 跨队列不可比（称 VRC2 ceiling 7.6、MyImm 5.0，4.78/3.76=63%/75%） | **关键数字全错** | 用实测 positive rate **澄清并纠正**，同时采纳其"报告 positive rate / 相对 ceiling"的合理建议 |
| 2 | 三个分析说了没给结果 + 单塔对比被 ladder 取代 | **部分对**（确实没给数字） | DeLong p、orientation、单塔配对检验**可补实算**；calibration sweep、HGB margin CI **缺数据**，如实说明 |
| 3 | DiscoTope-3.0 描述错误（说成 sequence-based / 只预测 linear） | **完全正确** | ✅ **已改**（正文 + 回复信两处） |

---

## 1. 第 3 条（DiscoTope）—— 已改完 ✅

审稿人完全正确。原论文（Høie et al., Front Immunol 2024, DOI 10.3389/fimmu.2024.1322712）证实 DiscoTope-3.0 是 structure-based、用 ESM-IF1 逆折叠、需 solved/AlphaFold 结构、预测 linear **和** conformational。

已改：
- `main_two_colour2.tex:64`："Recent methods extend this molecular scope through either structural or sequence representations: DiscoTope-3.0 is a structure-based predictor that takes solved or AlphaFold-modelled structures and uses ESM-IF1 inverse-folding representations to predict both linear and conformational B-cell epitopes, ..."
- `response_letter_draft_EN.md:52,56`：同口径。
- 编译通过（0 undefined）。
- **待办**：同步 `_submit_src/`、`_fig4_fix_build/` 的镜像 tex；重生成 R1_2 截图（锚点句变了）；`response_letter_preview.html`。

---

## 2. 第 1 条（EF@10）—— 审稿人数字错，采纳建议

### 实算证据（两个口径都算了）

| 口径 | VRC2 rate | VRC2 ceiling | VRC2 4.78 占比 | MyImm rate | MyImm ceiling | MyImm 3.76 占比 |
|---|---:|---:|---:|---:|---:|---:|
| **分组划分**（4.78/3.76 的来源，n=5769/11999） | 10.02% | **9.98** | **47.9%** | 12.63% | **7.92** | **47.5%** |
| 随机划分（本地 npz，n=5781/12000） | 19.53% | 5.12 | 93.4% | 20.1% | 4.98 | 75.6% |

- 审稿人称 ceiling 7.6/5.0、占比 63%/75% —— **两个口径都不成立**。7.6 疑似把"≥0.10 阈值阳性率 7.6%"误当成 ceiling。
- **"排名反转"是伪命题**：分组口径下两队列达上限比例几乎相等（47.9% vs 47.5%，VRC2 反略高），绝对顺序 4.78>3.76 保持。
- **实锤恒等式**：`EF@10 / ceiling ≡ Precision@10`（与 rate 无关）。Supplementary 已报 Precision@10=0.479/0.475，正好等于达上限比例——这是不依赖缺失标签的硬证据。
- 缺口：分组划分的 y_true 标签在本地/仓库都没有（合作方独立环境），分组 rate 是反推值，但经随机划分 top-decile 实算交叉验证一致，且恒等式使其可靠。

### 改法

1. **采纳审稿人合理建议**：在 Supplementary 的分组表加 positive rate 列 + EF 相对 ceiling 列（= Precision@10）。
2. **正文/回复信礼貌澄清**：用正确 endpoint-specific rate（10.0% / 12.6%；ceiling 9.98 / 7.92），4.78/3.76 = 47.9%/47.5% of ceiling，**无排名反转**。
3. 顺带修复 MASTER_AUDIT B3/B4 指出的"EF 数字未进正文"问题。

---

## 3. 第 2 条（三个分析 + 单塔对比）—— 部分补、部分如实说

### 3a. DeLong —— ✅ 可补（实算）

| 队列 | n | P3 AUC | scratch AUC | Δ | DeLong Z | **p** | bootstrap 95% CI |
|---|---:|---:|---:|---:|---:|---:|---|
| VRC2 | 5781 | 0.892026 | 0.883796 | +0.008230 | 3.931 | **8.46×10⁻⁵** | (0.00387, 0.01259) |
| MyImm | 12000 | 0.858478 | 0.860128 | −0.001650 | −1.317 | **0.188** | (−0.00411, 0.00076) |

点估计与回复信已报 +0.0082/−0.0016 逐位吻合 → 回复信补 p 值即可（"DeLong p=8.46×10⁻⁵ on VRC2; p=0.188 on MyImm"）。

### 3b. Score orientation —— ✅ 可补（有限度）

- MyImm 原始 AUROC 0.344044 → 反转 **0.655956**（审稿人算术对）；原始 ρ=−0.334、EF@10=0.201（<1，方向反）→ 支持"应反转"。
- VRC2 原始 0.426893 → 反转 **0.573107**。
- **可写**："Inverting the score restores above-chance AUROC (MyImm 0.656; VRC2 0.573) and is consistent with the expected epitope-prior direction; we therefore report the inverted orientation."
- **不可写**："已用原始逐样本分数独立验证"——bp3_scores.npz 截断（声明 46070×f4，实存约半）且无标签。

### 3c. 单塔 vs 六塔 —— ⚠️ 可补代理，非原请求

- 原请求 0.8711（single ESM2-650M）/0.8872（all six）来自 3-seed ablation，**无逐样本预测，精确配对检验算不出**。
- ladder 配对（t1 vs t6，t6≡P3）：VRC2 Δ=0.01785, p=2.8×10⁻¹², CI(0.0131,0.0228)；MyImm Δ=0.02658, p=1.6×10⁻³⁹, CI(0.0227,0.0305)。
- **可写**：补 ladder 首→六塔的配对检验结果，**明确标注这是 ladder 代理（与 3-seed ablation 不同运行）**，并保留原请求的 0.8711/0.8872 数字作背景。

### 3d. Calibration-ratio sweep —— ❌ 缺数据

- CSV 无 AUROC 列；ablation/transfer ladder 无 10/20/30/40% calibration ratio（只有 5/10/20/50% few-shot）。
- **如实说明**：现有数据不支持 10/20/30/40% 的完整扫描；已有的 few-shot ladder（0-shot/5%/10%/20%/50%）显示性能随校准预算增加而上升，可作为定性支撑，但不冒充完整 sweep。

### 3e. HGB margin CI —— ❌ 缺数据

- margin VRC2=0.0019 / MyImm=0.0071 数字核实无误，但**仓库无 HGB-emb 逐样本分数**，配对 CI 算不出。
- **如实说明**：point estimate 已报告，配对区间需 HGB 逐样本预测（当前未提供）；可承诺"若编辑/审稿人要求可提供"。

---

## 4. 执行清单（等你拍板）

- [ ] A. 第 3 条 DiscoTope：剩余镜像文件同步 + 重生成 R1_2 截图 + HTML 预览
- [ ] B. 第 1 条 EF：写 response（澄清 + 采纳建议）+ Supplementary 加 rate/ceiling 列 + 正文/表格同步
- [ ] C. 第 2 条：写 response（DeLong p、orientation、ladder 配对检验能补的补；calibration sweep/HGB CI 如实说明缺数据）
- [ ] D. 把 3 条新 Response 追加到 `response_letter_draft_EN.md` 末尾（第二 round，标注 NEW minor comment），加前言说明这是追加意见
- [ ] E. 三色归属：这三条是第二轮的追加意见，需确认来自哪位审稿人（用户之前拒绝"推测审稿人身份"，故**默认黑色/不标色**或用中性表述，不猜人）
- [ ] F. 重生成 PDF / 截图 / 打包 / 上传 GitHub / 更新 HANDOFF

**原则底线**（沿用已拒绝口径）：不从意见内容反推审稿人身份、不按人塞引用；第 E 项按"不猜人"处理。

---

## 5. 证据文件索引

- `_qa/R3_DISCOTOPE_FACT.md` — DiscoTope 事实核查（含原始论文 URL）
- `_qa/R3_EF_CEILING.md` — EF 随机口径实算
- `_qa/R3_EF_GROUPED_PROOF.md` — EF 分组口径实算 + 恒等式证明
- `_qa/R3_THREE_ANALYSES.md` — DeLong/calibration/orientation/单塔实算
- `_qa/R3_RESPONSE_DRAFTS.md` — 3 条英文 Response 草稿（含占位符，需按本方案回填）
- `_review3_data/calc_all.py` / `calc_results.json` — 全部实算脚本与结果
