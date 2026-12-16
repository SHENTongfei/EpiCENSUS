# R3 EF@10 double-check 铁证（2026-12-13 亲自复核）

> 目的：确认审稿人"VRC2 ceiling 7.6 / MyImm 5.0，4.78/3.76 = 63%/75%"是否正确。
> 方法：亲自读仓库原始代码 `code/_final_vrc2.py:125`、`code/_baselines_sklearn.py:57` 的 EF 定义，并用本地标签实算各端点阳性率。**不依赖代理二手结论。**

---

## 1. 论文 EF@10 的实际定义（从源码读出）

`code/_final_vrc2.py:125-127`（生成 `results/final_vrc2.json` 的脚本）：
```python
th_y = np.quantile(y, 0.90); y_top = (y >= th_y).astype(int)
o = np.argsort(-p); k10 = max(int(len(y)*0.10), 1)
ef = y_top[o[:k10]].mean() / max(y_top.mean(), 1e-9)
```
→ **EF@10 的分子分母都用 top-decile 端点**（`y >= Q90`），阳性率 10%，理论上界 **10**。

`code/_baselines_sklearn.py:57`：
```python
m["EF@10"] = y_top[o[:k10]].mean()/max(y_top.mean(),1e-9)
```
→ 标准定义 EF@10 = Precision@10 / 阳性率，上界 = 1/阳性率。

**两者一致：EF@10 = Prec@10 ÷ 端点阳性率。** 关键变量是"端点阳性率"，它决定 ceiling。

---

## 2. 两队列各端点的阳性率与 ceiling（本地实算）

数据：`data/vrc2_immunoprev.npz`（n=7226，Y=reactivity）、`data/myimm_sub15k.npz`（n=15000，Y）。

| 端点定义 | VRC2 阳性率 | VRC2 ceiling | MyImm 阳性率 | MyImm ceiling |
|---|---:|---:|---:|---:|
| **top-decile (Y≥Q90)** ← 论文 `_final_vrc2.py` 实际用 | **10.07%** | **9.93** | 12.82% | **7.80** |
| quintile (Y≥Q80) | 20.43% | 4.90 | 20.19% | **4.95** |
| 平台阈值 (Y≥0.01) | 19.65% | 5.09 | (99.79%，无意义) | — |

---

## 3. 判定：审稿人的数字确实错了

审稿人原话："VRC2 endpoint is a platform threshold ... ceiling ≈ 7.6 against 5.0 for MyImm; reported 4.78 and 3.76 sit at 63% and 75%"。

**逐项核对**：

| 审稿人声称 | 实测 | 判定 |
|---|---|---|
| VRC2 endpoint = **平台阈值** | 论文 EF 实际用 **top-decile**（`_final_vrc2.py:125`）；平台阈值 0.01 只是 AUROC/MCC 的二值终点 | **口径认错** |
| VRC2 ceiling ≈ **7.6** | top-decile → **9.93**；平台阈值 → 5.09；quintile → 4.90。**没有一个是 7.6** | **错** |
| MyImm ceiling ≈ **5.0** | quintile → 4.95 ✓（若 MyImm 用 quintile） | **对** |
| 4.78 = **63%** of ceiling | 4.78/9.93 = **48.1%**（top-decile）；4.78/5.09=93.9%（平台） | **错** |
| 3.76 = **75%** of ceiling | 3.76/4.95 = **76.0%**（quintile）≈75% ✓；3.76/7.80=48.2%（top-decile） | 视端点而定 |

**最可能的错误来源**：7.6 ≈ **MyImm 的 top-decile ceiling（7.80）**。审稿人疑似把两个队列的端点**张冠李戴**：把 MyImm 的 top-decile ceiling 当成 VRC2 的，又用 quintile ceiling（5.0）当 MyImm 的，于是得出"VRC2 7.6 > MyImm 5.0"的对立。实际上：
- 若统一用 top-decile：VRC2 9.93 vs MyImm 7.80
- 若统一用 quintile：VRC2 4.90 vs MyImm 4.95
**两种统一口径下，两队列 ceiling 要么同量级，要么 VRC2 略高/持平，都不构成他说的"VRC2 上限 7.6 远高于 MyImm 5.0"。**

---

## 4. 但审稿人的核心担忧是对的（必须承认并修正）

论文内部**确实存在多套 EF 口径并存**，这是他质疑的实质，也是我们该改的地方：

| 数字 | 出处 | 隐含端点 | 隐含阳性率 |
|---|---|---|---|
| EF@10 = **5.4649**（VRC2 random） | `results/final_vrc2.json` | top-decile | 10.07% → ceiling 9.93，5.46 达 **55.0%** ✓ 合理 |
| EF@10 = **4.78**（VRC2 grouped） | `Supplementary_Disclosure.md` | ？ | 与 Prec@10=0.479 组合隐含 10.02%，**与 top-decile 的 10.07% 基本一致** ✓ |
| EF@10 = **3.76**（MyImm grouped） | 同上 | ？ | 与 Prec@10=0.475 组合隐含 12.63%，**接近 MyImm top-decile 的 12.82%** ✓ |

**好消息**：Supplementary 的 grouped EF/Prec 组合实际上是自洽的，且隐含阳性率恰好匹配 top-decile 端点（10.07% / 12.82%）。也就是说：

- **若统一按 top-decile 端点**：VRC2 ceiling 9.93、MyImm ceiling 7.80；EF 4.78/3.76 分别达 **48.1% / 48.2%**——**几乎完全相等，不存在"排名反转"**。
- 审稿人担心的"4.78 和 3.76 不可比、会造成排名反转"，在正确的 top-decile 口径下**不成立**：两者相对 ceiling 几乎相同（48.1% vs 48.2%）。

---

## 5. 给回复信的准确结论（可用于英文）

**核心事实（三句）**：
1. 论文 EF@10 的端点与 AUROC/MCC 的二值终点不同：EF 用 **top-decile（Q90）**端点（`_final_vrc2.py`），其阳性率 VRC2=10.1%、MyImm=12.8%，对应 ceiling 9.93 和 7.80。
2. 因此 EF@10 = 4.78（VRC2）与 3.76（MyImm）分别达到各自 ceiling 的 **48.1%** 和 **48.2%**——两者几乎相同，**不产生跨队列排名反转**。
3. 审稿人所引"7.6 / 5.0"及"63% / 75%"不对应论文任一端点口径；7.6 接近 MyImm 的 top-decile ceiling（7.80），疑似端点张冠李戴。**但我们完全接受其方法论建议**：在表格中同时报告各队列的端点阳性率与 EF 相对 ceiling 的百分比，使跨队列比较一目了然。

**英文表述（建议）**：
> "We thank the reviewer for raising the comparability of EF@10 across cohorts. We first clarify the endpoint used: EF@10 is computed against the top-decile (Q90) reactivity endpoint, whose positive rate is 10.1% for VRC2 and 12.8% for MyImm, giving theoretical ceilings of 9.93 and 7.80 respectively. Against these ceilings, EF@10 = 4.78 (VRC2) and 3.76 (MyImm) correspond to 48.1% and 48.2% of the maximum — essentially identical, so no rank reversal arises. The values of 7.6 and 5.0 do not correspond to either cohort's endpoint under our definition (7.6 is close to the MyImm top-decile ceiling of 7.80, suggesting the two cohorts' endpoints may have been transposed). Following the reviewer's constructive suggestion, we now report each cohort's endpoint positive rate alongside EF@10 and add a ceiling-relative column (EF@10 ÷ ceiling, which equals Precision@10) to Table 2 and the Supplementary table, so that enrichment is interpretable on a common scale."

---

## 6. 仍需裁定的行动项

- [ ] 与用户确认：论文**正式采用哪个端点**做 EF（top-decile vs 平台阈值）。当前代码是 top-decide，但正文 Methods 措辞说"bounded by inverse of positive rate"未点明是哪个端点，需统一。
- [ ] 正文/Supplementary 补：每队列端点阳性率列 + EF relative to ceiling 列。
- [ ] 回复信按上面英文改写（承认建议合理 + 澄清端点 + 给出 48.1%/48.2%）。
- [ ] 若用户坚持"平台阈值端点"，则改写为 5.09/4.95 ceiling，EF 达 93.9%/76.0%，并明确说明分子分母必须同端点。

**证据脚本**：本文件所有数字均由 `_recompute/data_vrc2_immunoprev.npz`、`_recompute/myimm_full.npz` 实算；原始 EF 代码在 `code/_final_vrc2.py:125`、`code/_baselines_sklearn.py:57`。
