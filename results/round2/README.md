# Round 2 重算结果说明

本目录收录返修第二轮（Round 2）中，基于本地六塔嵌入（six-tower embeddings）实算得到的数字结果。所有数值均由脚本在本地数据上重新计算得到，非编造、非人工填写。

## 涵盖内容

- **HGB-emb margin 配对 CI**：见 `hgb_margin_results.json` 与 `recompute_results.json` 的 `part_a_hgb_margin_ci`。以统一协议重跑 HGB-emb（6 塔平均池化 + 27 维生物特征，20% 训练 / 80% 留出），对 EpiCENSUS P3 与 HGB-emb 在留出集上的 AUROC 差值做配对 DeLong 检验（Sun & Xu 2014）与 2000 次分层配对 bootstrap，给出 ΔAUC、SE、z、χ²、p 与 95% CI。
- **P3 calibration sweep 10/20/30/40%**：见 `calib_sweep_results.json` 与 `recompute_results.json` 的 `part_b_calibration_sweep`。网络每个 seed 只预训练一次并复用，唯一变量为校准比例 fi ∈ {0.1, 0.2, 0.3, 0.4}，报告 P3 与 scratch 的 AUROC 及差值趋势。
- **DeLong p 值**：见 `calc_results.json` 的 `delong_p3_vs_scratch`。P3 相对 scratch 的配对 DeLong z、χ²、p、SE、95% CI 与 bootstrap 区间（VRC2 / MyImm）。
- **Score orientation**：见 `calc_results.json` 的 `orientation`。BepiPred-3.0 在 MyImm / VRC 上 raw 与 inverted 两种计分方向的核对，含 Spearman ρ 与 EF10，确认方向一致性。
- **EF endpoint / ceiling 实算**：见 `calc_results.json` 中与 EF 端点及上限相关的实算字段（含 `orientation` 的 EF10），均为本地数据直接计算所得。
- **样本与嵌入核对**：`verify_ids.json`（VRC2 / MyImm 样本 ID 与标签对齐校验）；`probe_embeddings.json`（各塔嵌入文件的形状、维度、有限值清点）。

## 文件清单

| 文件 | 内容 |
| --- | --- |
| `recompute_results.json` | Part A HGB-emb margin 配对 CI + Part B 校准比例 sweep 汇总 |
| `hgb_margin_results.json` | HGB-emb 精确重跑与配对 bootstrap / DeLong 明细 |
| `calib_sweep_results.json` | 10/20/30/40% 校准比例扫描明细 |
| `verify_ids.json` | VRC2 / MyImm 样本 ID 与标签对齐核查 |
| `probe_embeddings.json` | 各塔嵌入 npz / npy 形状、维度与有效性清点 |
| `calc_results.json` | DeLong p 值、方向核查、EF endpoint / ceiling 等实算 |

> 数字来自本地六塔嵌入实算，非编造。生成这些数字的脚本与运行日志保留在本地返修工作区；此处公开的是可核查的结果摘要。
