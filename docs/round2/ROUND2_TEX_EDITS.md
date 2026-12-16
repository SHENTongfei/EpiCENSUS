# 第二轮 minor comment：正文修订记录（绿色 = 本轮改动）

文件：`_frontier_extract/main_two_colour2.tex`
颜色规则：本轮新增内容一律 `\textcolor{revgreen}{...}`（定义于第 19–20 行，`HTML 2E7D32`）。第一轮颜色（revblue/revred/revpurple）已在文件头定义处全部置黑（`HTML 000000`），本轮**未新增任何 revblue/revred/revpurple 文本**。

编译：`cd _frontier_extract && pdflatex -interaction=nonstopmode -halt-on-error main_two_colour2.tex`，两遍，**0 error**，23 页，输出 `main_two_colour2.pdf`。
残留 warning 均为改动前既有项：`Overfull \hbox`（第 53 行标题页、第 199--210 行 Table 2）、`Float too large for page`（第 217、364 行图）。本轮新增段落无 overfull、无 underfull 提示。

## 改动清单（4 处，全部为新增句）

### 1. Methods §2.7 Metrics（第 154 行）— EF 端点、positive rate、ceiling
在原有"bounded by the reciprocal of cohort prevalence"（第一轮红→黑）之后新增绿句：
- 明确 EF@K 随端点患病率反向缩放，故每队列须同时报告 positive rate 与 ceiling `1/positive rate`；
- **top-decile 端点 $Y \geq Q_{0.90}$**：VRC2 positive rate **10.1%**、ceiling **9.93**；MyImm **12.8%**、ceiling **7.80**；
- EF@10 **4.78 / 3.76** 分别为各自 ceiling 的 **48.1% / 48.2%**；
- 显式写出恒等式 **EF@10 ÷ ceiling ≡ Precision@10（0.481 / 0.482）**，据此两队列可比。

### 2. Results §3.2 迁移段末（第 285 行）— DeLong p 值 + calibration sweep 四档
新增绿句（接在 three-seed ladder 段之后）：
- 配对 DeLong（同一 20% 划分的逐样本预测，**与上文 three-seed ladder 均值属不同 run，已在文中注明**）：VRC2 ΔAUROC **+0.0082，p = 8.5×10⁻⁵**；MyImm **−0.0016，p = 0.188**；
- calibration ratio sweep（10/20/30/40%，3 seeds）held-out AUROC：VRC2 **0.867 / 0.889 / 0.891 / 0.896**，MyImm **0.845 / 0.858 / 0.861 / 0.865**；
- 定性句改为**事实陈述**：AUROC 随校准预算单调上升（P3 与 scratch 都是），P3−scratch 差异全程小（VRC2 Δ≈+0.005~+0.006；MyImm Δ≈−0.005）且**不随校准集增大而收窄**。
- 说明：原稿正文**并无**"advantage most evident at small calibration"这一句（该表述只存在于回复信 `response_letter_draft_EN.md:70`），故本处无删除动作，仅补入事实化数字陈述。回复信建议同步改写。

### 3. Results §3.2 VRC2 段（第 283 行）— HGB margin 配对 CI
在"edged out the embedding-fed histogram-gradient-boosting baseline"之后新增绿句：
- HGB-emb 论文值 VRC2 **0.8898**、MyImm **0.8526**；
- 同一 calibration/held-out 划分上重训 HGB-emb 的配对 margin：VRC2 **+0.0023（95% CI −0.0029 to 0.0074，不显著）**；MyImm **+0.0058（95% CI 0.0023 to 0.0093，显著）**；
- 结论措辞降级为"MyImm 上成立、VRC2 上仅方向性"，与 CI 一致。

### 4. Results §3.4 Ablation 段（第 353 行）— 单塔 vs 六塔 + ladder 配对 p
在"signal is distributed across encoders"一句后新增绿句：
- 请求的对比数字：最强单塔 **0.8711** vs 六塔 **0.8872**（VRC2，Table `tab:ablations`）；
- 说明 three-seed 消融未保留逐样本预测，故配对检验在 cumulative tower ladder 上做：VRC2 **Δ+0.0178，p = 2.8×10⁻¹²**；MyImm **Δ+0.0266，p = 1.6×10⁻³⁹**（配对 DeLong）；
- 明确注明 **ladder 与 Table 6 的 three-seed 消融是不同 run**，配对检验支持集成增益的方向与显著性，而非 0.8711 vs 0.8872 这一精确 margin。

## 表格处理（comment 4）
未改动任何表格结构。Table 2（headline，`tab:headline`）与 Table 5（`tab:genus`）都只有 EF@10 列，加 positive-rate 列会牵动列宽与全部数值口径（随机划分 EF 为 4.32/3.13，而 4.78/3.76 属抗原分组划分，二者 ceiling 不同源），故按任务允许的方式**只在正文 Methods 用文字给出 positive rate 与 ceiling**，避免把两套划分的 ceiling 混进同一张表。

## 颜色/嵌套自检
脚本逐字符扫描 4 个正文 `revgreen` span（共 6 个匹配，含 1 个 `\newcommand` 定义）：
- 括号全部平衡；**无嵌套其他颜色**（span 内不含 revblue/revred）；**无未转义 `%`**；
- 渲染核对页：p6（Methods EF 段）、p10（HGB + DeLong + sweep）、p12（单塔 vs 六塔）三页截图确认绿色正常、公式（$p=8.5\times10^{-5}$、CI、$\Delta$AUROC）无重叠或溢出。截图暂存 `_qa/pg6-06.png`、`_qa/pg10img-10.png`、`_qa/pg12-12.png`（可删）。

## 需主 agent 确认的一处口径
Methods 新句把 4.78 / 3.76 与 10.1% / 12.8%（ceiling 9.93 / 7.80）绑定为"抗原分组划分（antigen-grouped）"口径，Table 2 的 4.32 / 3.13 属随机划分口径。若最终提交稿把 4.78 / 3.76 并入主表，需同时改表注口径，否则读者会将两套 EF 值并读。回复信与 Supplementary 的 positive-rate 列应同步使用 10.1% / 12.8%。
