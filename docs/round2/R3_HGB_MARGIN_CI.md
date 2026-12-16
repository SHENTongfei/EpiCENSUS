# R3 — HGB-emb 重训 + EpiCENSUS vs HGB 配对 margin CI

结论：**算出来了，且是用本机数据真正重算的，不是子集近似、不是编造。**
HGB-emb 完全复现论文口径（VRC2 差 −0.000032，MyImm 差 +0.000047）。
配对 CI 表明：**VRC2 的 margin 不显著（CI 跨 0），MyImm 的 margin 显著（CI 不跨 0）**。

## 1. 口径（与论文 `C:/EpiPrev/code/run_baselines_vrc2_myimm.py` 逐行一致）

- 特征：6 个 mean-pooled PLM 塔 `prot_t5_xl / esm2_650M / esm2_150M / esm2_35M / ankh_base / esm2_3B`，逐塔 z-score 后拼接；再加 27 维稳定 bio 特征（`|mean(Fh)−mean(Fv)|/(std(Fh)+std(Fv)+1e-8)` ≤ 90% 分位）。
- 标签：`Bv=(Y>=0.01)`；`Bm=(Y>=quantile(Y,0.80))`。
- 划分：**一个共享的 `RandomState(42)`** 先抽 VRC2 的 20% calibration，再抽 MyImm 的 20%；其余 80% 为 held-out。
  （关键坑：若对每个队列各自 reset seed，MyImm 会错分到 0.854735；已修正。）
- 模型：`HistGradientBoostingClassifier(max_iter=200, random_state=42)`，在 20% calibration 上训练，在 80% held-out 上 `predict_proba`。
- EpiCENSUS 分数：`_review3_data/results_preds_e2_paired_p3_scratch.npz` 的 P3（= `results_preds_e2_tower_ladder.npz` 的 t6）。
- 检验：配对 DeLong（Sun & Xu 2014）+ 分层配对 bootstrap（B=2000, seed=42），统计量 = AUC(EpiCENSUS) − AUC(HGB)。

## 2. 结果

| 队列 | n(calib/held) | HGB 复现 / 论文 | EpiCENSUS(P3) 本地 / 论文 | margin 复现 / 论文 | DeLong 95% CI | Bootstrap 95% CI | p (DeLong) |
|---|---|---|---|---|---|---|---|
| VRC2 | 1445 / 5781 | **0.889768** / 0.8898 (Δ=−0.000032) | **0.892026** / 0.8917 (Δ=+0.000326) | **0.002258** / 0.0019 | **[−0.002868, 0.007384]** | **[−0.002788, 0.007345]** | 0.388 |
| MyImm | 3000 / 12000 | **0.852647** / 0.8526 (Δ=+0.000047) | **0.858478** / 0.8597 (Δ=−0.001222) | **0.005831** / 0.0071 | **[0.002347, 0.009316]** | **[0.002324, 0.009386]** | 0.00104 |

DeLong SE：VRC2 0.002615（z=0.863）；MyImm 0.001778（z=3.280）。

## 3. 必须如实说明的三点

1. **不是子集近似。** held-out 是 20% calibration 的精确补集：VRC2 5781 = 7226−1445，MyImm 12000 = 15000−3000。逐样本核对：paired npz 的 `*_ids` 解析出的下标与 held-out 下标**逐位相等**，`y_bin`、`y_true` 也逐一相等；`p3 == t6`（atol 1e-6）。因此配对检验合法。
2. **HGB 口径对上了（误差 <5e−5）；EpiCENSUS 的本地逐样本 P3 与论文 headline 数字有小差异**（VRC2 +0.000326、MyImm −0.001222），所以复现 margin 分别是 0.002258 / 0.005831，而非审稿人引用的 0.0019 / 0.0071。论文 headline 的 P3 是另一seed集/运行，本地没有其逐样本分数；这里用的是现有 paired npz 的逐样本分数，绝不把论文数字塞进去冒充复现。
3. **结论方向不能夸。** VRC2 的 margin 区间跨 0（p=0.388），不能声称显著；MyImm 的区间不跨 0（p≈0.001）。此前 `_qa/R3_THREE_ANALYSES.md` 写"算不出"已过时，以此文件为准。

## 4. 产出文件

- `_recompute/hgb_margin_ci.py`：重训 + 配对检验脚本（可复跑，约 9 分钟，`C:/Users/TS/.conda/envs/EpiPrev/python.exe`）。
- `_recompute/hgb_margin_results.json`：全部原始数值（含 alignment、SE、z、p、CI）。
- `_recompute/hgb_scores_{vrc2,myimm}.npy`：HGB 在 held-out 上的逐样本分数（配对证据）。
- `_recompute/hgb_margin_run.log`：运行日志。
