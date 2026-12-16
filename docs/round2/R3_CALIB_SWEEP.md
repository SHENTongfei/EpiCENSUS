# R3 — P3 calibration-ratio sweep 本机复算（10/20/30/40%）

> 结论先行：**严格 P3 sweep 已算出数字**，10/20/30/40% 四档、VRC2 与 MyImm 两个队列、P3 与 scratch 两组的 held-out AUROC 全部有值（3 seeds, CPU）。
> 但**算出来的趋势不支持回复信现有定性表述**“this advantage is most evident at small calibration budgets and narrows as the calibration fraction increases”。详见第 4 节，不能放水。

---

## 1. 算法理解：P3 = shrink-perturb transfer

依据原实现 `C:/EpiPrev/code/_final_p3.py`：

1. **预训练**：HFC 主集（46,070 条）上训练 4 层 MLP（256→128→64→1，dropout 0.35/0.175），AdamW lr=5e-4、weight_decay=1e-3、CosineAnnealing、250 epoch、每 epoch 4096 随机 mini-batch。输入 = 六个 PLM tower（prot_t5_xl 1024 + esm2_650M 1280 + esm2_150M 640 + esm2_35M 480 + ankh_base 768 + esm2_3B 2560 = 6752 维，各自 z-score）+ 27 维生物特征（HFC vs 目标 shift 最小的 90% 分位，即 `inv` 模式），共 6779 维（`_final_p3.py:16,62-67,87-96`）。
2. **shrink-perturb**：对**每个参数** `p ← 0.7·p + N(0, 0.05)`，即权重收缩加高斯扰动，**不重训编码器**（`_final_p3.py:109-112`）。
3. **目标队列校准**：用目标队列随机抽出的 `fi` 比例带标签样本，对扰动后的同一网络做 100 epoch 全批微调（AdamW lr=1e-4, wd=1e-3, CosineAnnealing）；剩余样本为 held-out（`_final_p3.py:98-107,136-147`）。
4. **"calibration ratio" = 目标队列中被用作校准集的标签比例**，不是阈值校准比例、不是 PLM 微调比例。原论文固定 20%（`_final_p3.py:3,150-172`），审稿人要求补 10/20/30/40%。
5. 终点：VRC2 `Bv=(Y≥0.01)`，MyImm `Bm=(Y≥Q80(Y))`；AUROC 用二元终点（`_final_p3.py:28-38`）。

复算脚本 `_recompute/recompute_hgb_calib.py:199-295`（PART B）严格照搬上述协议，仅做两点工程改动：CPU 运行；**每个 seed 的预训练网络只训一次，跨 4 个 ratio 复用**，使 ratio 成为唯一变量（预训练不受 ratio 污染）。

---

## 2. 复算设置与数据基础

- 数据：`C:/EpiPrev/data/hfc_immunoprev_train.npz`（46,070）、`vrc2_immunoprev.npz`（7,226）、`myimm_sub15k.npz`（15,000）。
- 嵌入：`hfc_embeddings/hfc/`、`vrc2_embeddings/vrc2/`、`myimm_embeddings/myimm/`，六塔齐备、行数与标签一致、全有限值（探针 `_recompute/calib_probe.py`）。VRC2 嵌入 ids 为 `vrc2_N`，与冻结 split 的 held-out ids 对应（`_recompute/verify_ids.json:28-49`）。
- 每 ratio：rng42 抽校准集，P3 与 scratch 用相同 seed 初始化；scoring 为 3-seed 预测均值。
- 运行：`recompute_hgb_calib.py --part b --ratios 0.1,0.2,0.3,0.4 --seeds 0,1,2 --out _recompute/calib_sweep_results.json`，耗时 1035.8 s。输出：`_recompute/calib_sweep_results.json`、日志 `_recompute/calib_sweep_log.txt`。

### 严格 P3 结果（held-out AUROC）

| 队列 | 校准比例 | n_cal | n_test | **P3 AUROC** | scratch AUROC | Δ(P3−scratch) |
|---|---:|---:|---:|---:|---:|---:|
| VRC2 | 10% | 722 | 6504 | **0.867421** | 0.862316 | +0.005106 |
| VRC2 | 20% | 1445 | 5781 | **0.888546** | 0.883511 | +0.005035 |
| VRC2 | 30% | 2167 | 5059 | **0.891252** | 0.885065 | +0.006188 |
| VRC2 | 40% | 2890 | 4336 | **0.895868** | 0.890288 | +0.005580 |
| MyImm | 10% | 1500 | 13500 | **0.845429** | 0.851328 | −0.005900 |
| MyImm | 20% | 3000 | 12000 | **0.858040** | 0.862923 | −0.004882 |
| MyImm | 30% | 4500 | 10500 | **0.861095** | 0.866315 | −0.005220 |
| MyImm | 40% | 6000 | 9000 | **0.864677** | 0.869526 | −0.004849 |

**是否为严格 P3：是**（算法、超参、终点、split 逻辑与原实现一致；差异仅见第 5 节）。

**一致性校验**：20% 档复算 VRC2=0.8885 / MyImm=0.8580，与冻结配对分析 `results_preds_e2_paired_p3_scratch.npz` 的 P3=0.8920 / 0.8585 逐位接近；MyImm Δ 为负，与已算 DeLong p=0.188、方向不利于 P3 一致。故本 sweep 与回复信所引数字是同一口径，不是另一套运行。

---

## 3. 近似对照：transfer ladder（**不是** P3 calibration sweep）

若只需“校准预算↑→性能↑”的定性支撑，`_review3_data/results_transfer_ladder.json`（源自 `C:/EpiPrev/code/_transfer_ladder.py`）有现成 few-shot 阶梯。但它与 P3 **不同协议**：单塔 prot_t5_xl、smooth-L1 logit 回归、80 epoch、3 seeds、5/10/20/50%，且 VRC 用的是 `vrc_embeddings/vrc` + 本地已缺失的 `vrc_immunoprev_train.npz`。只能标注为 ladder，不能冒充 P3 sweep。

| 队列 | 0-shot | 5% | 10% | 20% | 50% |
|---|---:|---:|---:|---:|---:|
| VRC2 | 0.562018 | 0.615625 | 0.638627 | 0.667724 | 0.685142 |
| MyImm | 0.343632 | 0.732005 | 0.733445 | 0.743171 | 0.752857 |

（MyImm 0-shot <0.5 为反向计分，见 `_qa/R3_THREE_ANALYSES.md` 第 C 节。）

---

## 4. 对回复信原句的直接影响（重要，不放水）

回复信 `response_letter_draft_EN.md:70` 现写：“the sweep indicates that this advantage is most evident at small calibration budgets and narrows as the calibration fraction increases.”

本次实算显示：

- 两条曲线的 **AUROC 都随校准预算单调上升**（VRC2 P3 0.8674→0.8959；MyImm 0.8454→0.8647）。
- **VRC2 的 P3 优势没有随比例增加而收窄**：Δ = +0.0051 / +0.0050 / +0.0062 / +0.0056，基本恒定（30% 反而最大）。
- **MyImm 上 P3 在全部四档都略差于 scratch**：Δ ≈ −0.005，且没有收窄趋势。
- 因此原句**不被数据支持**，建议删除或改写为事实陈述，例如：“AUROC increases with calibration size for both P3 and scratch; the P3–scratch difference remains small across 10–40% calibration (VRC2 Δ ≈ +0.005–0.006; MyImm Δ ≈ −0.005) and does not show a consistent narrowing.” 这样既补了数字，又不制造不存在的效应。

---

## 5. 缺口与偏差（如实记录）

1. **非逐位复现**：CPU torch 2.14.1+cpu（原运行 CUDA）；3 seeds（原主结果 5 seeds）；跨 ratio 复用预训练权重时每档重置 RNG，shrink-perturb 噪声采样序列与原顺序执行不同。绝对 AUROC 与原 GPU  ensemble 会有小差异，趋势可信。
2. **VRC2 数据源偏差**：原 `_final_p3.py:26,29` 用 `vrc_embeddings/vrc` + `vrc_immunoprev_train.npz`，后者**本地不存在**；复算用任务指定的 `vrc2_embeddings/vrc2` + `vrc2_immunoprev.npz`（与冻结配对分析同源）。这是唯一可用的本地对齐组合。
3. **工作区另有一套旧运行**：`results_final_p3_externals.json` 的 VRC ensemble=0.7005、MyImm=0.8597，与回复信所用 0.8917/0.8597 不是一回事，**不可混引**；本 sweep 与后者同口径。
4. **未做统计显著性**：本 sweep 每档为 3-seed 集成单点，未对各档 Δ 做配对 DeLong/bootstrap；已冻结的 20% 档显著性见 `_qa/R3_THREE_ANALYSES.md`（VRC2 p=8.46e-5；MyImm p=0.188）。若要声称“随比例收窄/扩大”，还需逐档配对 CI，当前没有。
5. 校准子集每档用 rng42 重新采样，**未逐位验证是否嵌套**；不影响各档自身的 held-out 隔离。

---

## 6. 文件索引

- 机器可读结果：`_recompute/calib_sweep_results.json`
- 复算脚本：`_recompute/recompute_hgb_calib.py:198-315`（PART B）；已加 `--out` 避免与其他 agent 的 PART A 抢写 `recompute_results.json`
- 原协议：`C:/EpiPrev/code/_final_p3.py:87-147`
- ladder：`_review3_data/results_transfer_ladder.json`、`C:/EpiPrev/code/_transfer_ladder.py:121-156`
- 数据探针：`_recompute/calib_probe.py`、`_recompute/verify_ids.json`
