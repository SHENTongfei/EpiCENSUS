# Round 2 返修透明度记录（docs/round2/）

本目录公开收录 EpiCENSUS（Frontiers in Immunology，稿件 2009787）**第二轮返修**的核心底稿，
作为可公开核查的透明度记录。文件来源分为两类：

- 4 份基础文档来自 revision 仓库 `SHENTongfei/EpiCENSUS-revision` 的 `docs/`；
- 其余文档来自返修工作区 `_qa/` 与根目录（交接文档、回复信 Markdown 源）。

本目录**只含文档**，不涉及 `code/` 或 `results/`。

## 一、第二轮返修做了什么

提交后编辑部追加了 3 条 minor comments，本轮工作已全部用**实算数字**处理并再次投稿：

| # | 追加意见 | 审稿人对错 | 处置 |
|---|---|---|---|
| 1 | EF@10 跨队列不可比（称 VRC2 ceiling 7.6、MyImm 5.0，4.78/3.76=63%/75%） | 关键数字全错 | 用实测 positive rate 澄清纠正，同时采纳其"报告 positive rate / 相对 ceiling"的合理建议 |
| 2 | 三个分析说了没给结果 + 单塔对比被 ladder 取代 | 部分对（确实没给数字） | DeLong p、orientation、单塔/六塔配对检验可补实算；calibration sweep、HGB margin CI 已严格复算（见下） |
| 3 | DiscoTope-3.0 描述错误（说成 sequence-based / 只预测 linear） | 完全正确 | 已改（正文 + 回复信两处） |

### 绿色标记

第二轮**新改内容以绿色 `#2E7D32` 标记**（`\textcolor` / `\colorbox` 包裹），
便于编辑与审稿人逐处核对。正文共 4 处、214 个绿色 span；第一轮蓝色标记保留。

### 关键实算数字

- **HGB-emb 复现**：VRC2 `0.889768`（论文 0.8898，差 0.00003）/ MyImm `0.852647`（0.8526，差 0.00005）。
- **HGB margin CI**：VRC2 `+0.002258`, p=0.388, 95% CI `[−0.0029, 0.0074]`（不显著）；
  MyImm `+0.005831`, p=0.001, 95% CI `[0.0023, 0.0093]`（显著）。
- **DeLong（P3 vs scratch）**：VRC2 `+0.008230`, Z=3.931, p=8.46×10⁻⁵, CI `(0.00387, 0.01259)`；
  MyImm `−0.001650`, Z=−1.317, p=0.188, CI `(−0.00411, 0.00076)`。
- **Calibration-ratio sweep（10/20/30/40%）**：VRC2 P3 `0.8674/0.8885/0.8913/0.8959`；
  MyImm `0.8454/0.8580/0.8611/0.8647`。据此据实改写了回复信中"随校准比例增加而收窄"的说法。
- **EF@10 恒等式**：`EF@10 / ceiling ≡ Precision@10`；4.78/3.76 = 47.9%/47.5% of ceiling（9.98/7.92），**无排名反转**。

## 二、两轮回复信

- `response_letter_draft_EN.md` —— 第一轮回复信 Markdown 源（2026-12-12 已提交）。
- `response_letter_round2_draft_EN.md` —— 第二轮回复信 Markdown 源（追加 3 条 minor comments，5 页 PDF 源）。

## 三、文件索引

| 文件 | 说明 |
|---|---|
| `00_START_HERE.md` | 接手者一页纸说明（来自 revision 仓库 docs/） |
| `07_statistics_protocol.md` | 统计方案（来自 revision 仓库 docs/） |
| `08_provenance_and_ethics.md` | 来源与伦理（来自 revision 仓库 docs/） |
| `DECISIONS.md` | 关键决策记录（来自 revision 仓库 docs/） |
| `R3_ACTION_PLAN.md` | 三条追加意见的改法方案与实算硬数字 |
| `R3_EF_DOUBLECHECK.md` | EF@10 double-check（分组口径 + 恒等式） |
| `R3_HGB_MARGIN_CI.md` | HGB margin 配对 CI 实算 |
| `R3_CALIB_SWEEP.md` | calibration sweep 实算 |
| `ROUND2_TEX_EDITS.md` | 第二轮 LaTeX 逐处改动清单（绿色标记） |
| `HANDOFF.md` | 完整交接文档（含第 8 节第二轮返修） |
| `response_letter_draft_EN.md` | 第一轮回复信 Markdown 源 |
| `response_letter_round2_draft_EN.md` | 第二轮回复信 Markdown 源 |
| `README.md` | 本说明文件 |

> 透明性声明：以上为返修过程原始工作底稿的原样公开，含中间判断与自我纠错记录，
> 不代表最终发表版本；最终结论以发表论文与正式回复信为准。
