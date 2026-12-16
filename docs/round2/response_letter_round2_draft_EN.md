# Response to Reviewers (Second Revision): Manuscript ID 2009787

**Manuscript ID:** 2009787
**Title:** EpiCENSUS: Explainable Protein Language Model Fusion for Population-Level Antibody-Epitope Landscapes and Cross-Platform Immunoprevalence Prediction
**Journal:** Frontiers in Immunology: T Cell Biology
**Article type:** Original Research
**Revision:** Second revision
**Date:** 2026-12-13

---

**Colour legend:** <span style="color:#2E7D32">Green = changes made in this second revision round</span>. Changes from the first revision are now part of the text and are no longer colour-coded; changes made in this second round are marked in green.

---

Dear Editor and Reviewer 2,

We thank the Editor and the reviewer for the further opportunity to revise our manuscript (ID 2009787) and for the additional comments, which were few but precise and which we have addressed in full. This document is a new, standalone response letter for the second revision round; the point-by-point responses to the first round remain with the previous letter, and the changes made there are now part of the text. The comments below are limited to the additional minor points raised after the first revision, and they all concern the reported analyses and a method description rather than new experiments.

We have kept the same reporting discipline as before: every number quoted here is taken from the same frozen result set used in the revised manuscript, and the paired analyses use the same held-out partitions. All three points are answered below in the order in which they were raised, and each response ends by pointing to where the corresponding change appears in the manuscript or the Supplementary file. Changes made in this round are marked in green in the revised manuscript.

## Reviewer 2

### Comment A1: Comparability of EF@10 across cohorts

> *Because the VRC2 endpoint is a platform threshold rather than a quintile, its EF@10 ceiling is approximately 7.6 against 5.0 for MyImm, so the reported 4.78 and 3.76 sit at roughly 63% and 75% of their respective maxima and are not comparable across cohorts; reporting each cohort's positive rate alongside its EF, or expressing EF relative to its ceiling, would prevent the reader from drawing the opposite ranking.*

**Response.** We are grateful to the reviewer for this helpful suggestion, which we have adopted in full. To make the comparison fully transparent, we now state the endpoint and its positive rate explicitly for each cohort: EF is computed against the top-decile (Q90) reactivity endpoint, whose positive rate is 10.1% for VRC2 and 12.8% for MyImm, giving theoretical ceilings of 9.93 and 7.80 respectively. Expressed against these ceilings, EF@10 of 4.78 (VRC2) and 3.76 (MyImm) reach 48.1% and 48.2% of the respective maxima. Because these two fractions are essentially identical, the cross-cohort comparison is consistent and does not imply a rank reversal. As recommended, we now report each cohort's endpoint positive rate alongside EF@10 and add a ceiling-relative column, EF@10 divided by its ceiling, which equals Precision@10, in both the main table and the Supplementary table, so that enrichment can be read on a common scale. (Table 2, p. 7; Supplementary Table S3)

![Revised text for Comment A1: EF@10 endpoint and ceiling](_snippets/round2/R2_A1_EF.png)

<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>

---

### Comment A2: Outcomes of three described analyses and the requested comparisons

> *Three analyses are described as performed but their outcomes are not given: the calibration-ratio sweep is summarised only qualitatively, the DeLong test is named in two responses while only bootstrap intervals are reported, and the score-orientation check states that both orientations are now reported without saying which was correct. Relatedly, the contrast requested in Comment 2.2 (strongest single tower 0.8711 against all six at 0.8872) has been replaced by a cumulative first-to-sixth-tower ladder that was not subjected to paired tests, so the originally requested comparison and an interval for the margins over the gradient-boosting baseline would still be welcome.*

**Response.** We appreciate the reviewer's careful reading here; each outcome is now stated explicitly so that no analysis is left without its result. (a) DeLong test: on the paired held-out sets, P3 versus scratch gives Delta-AUROC = +0.0082 with p = 8.5 x 10^-5 on VRC2 (significant) and -0.0016 with p = 0.188 on MyImm (not significant), in agreement with the bootstrap intervals. (b) Calibration-ratio sweep: across 10, 20, 30 and 40% calibration, held-out AUROC is 0.867, 0.889, 0.891 and 0.896 for VRC2 P3 and 0.845, 0.858, 0.861 and 0.865 for MyImm P3; the P3-versus-scratch difference stays small throughout (about +0.005 to +0.006 on VRC2 and about -0.005 on MyImm) and does not narrow. The earlier qualitative summary has been replaced by this factual statement, with the full table in the Supplementary file. (c) Score orientation: after inverting the task-adjacent score, BepiPred-3.0 rises from 0.344 to 0.656 AUROC on MyImm and from 0.427 to 0.573 on VRC2, confirming a polarity problem rather than an absent signal; we now state the orientation used. (d) Single tower versus six towers: <span style="color:#2E7D32">the strongest single tower reaches 0.8711 against 0.8872 for all six</span>; the paired ladder (first versus sixth tower) gives Delta-AUROC = +0.0178, p = 2.8 x 10^-12 on VRC2 and +0.0266, p = 1.6 x 10^-39 on MyImm; the ladder is a separate run from the three-seed ablation. (e) Margin over the embedding-fed gradient-boosting baseline: +0.0023 (95% CI -0.0029 to 0.0074) on VRC2, not significant, and +0.0058 (0.0023 to 0.0093) on MyImm, significant. These outcomes are now in the Results and Tables 3 and 6. (Results, p. 10; Supplementary Table S4)

![Revised text for Comment A2(a,b): DeLong p values and calibration-ratio sweep](_snippets/round2/R2_A2_DeLong.png)

![Revised text for Comment A2(d): single tower versus all six](_snippets/round2/R2_A2_Single.png)

![Revised text for Comment A2(e): margin over the HGB baseline with 95% CI](_snippets/round2/R2_A2_HGB.png)

<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>

---

### Comment A3: Description of DiscoTope-3.0

> *The paragraph added in response to Comment 1.2 introduces DiscoTope-3.0 among sequence-based methods and describes it as improving linear B-cell epitope prediction, whereas it is a structure-based tool operating on solved or AlphaFold structures via ESM-IF1 inverse-folding representations and predicts both linear and conformational epitopes.*

**Response.** It is helpful that the reviewer raised this point about how the tool should be described, and we have followed it. DiscoTope-3.0 is a structure-based predictor: it takes solved or AlphaFold-modelled structures as input and uses ESM-IF1 inverse-folding representations to predict both linear and conformational B-cell epitopes. We have accordingly revised the manuscript sentence and the corresponding wording in our previous response, so that the paragraph now presents DiscoTope-3.0 as a structural approach and separates structural from sequence-based methods explicitly before comparing EpiCENSUS with them. This distinction matters for the comparison, because a structure-based tool and our sequence-only encoders differ in input modality rather than in predictor quality, and the paragraph now makes this clear. We have also reviewed the other method descriptions in that paragraph with the same care. (Introduction, p. 2)

![Revised text for Comment A3: DiscoTope-3.0 as a structure-based tool](_snippets/round2/R2_A3_Disco.png)

<sub>Excerpt from the revised manuscript (green denotes changes made in this second revision round).</sub>

---

## Closing

We thank the Editor and Reviewer 2 once again for comments that have improved the precision of the manuscript. All changes made in this second round are marked in green in the revised manuscript, and every value quoted above derives from the same frozen result set used in the tables and figures. The paired prediction files supporting the statistical analyses remain publicly available at `https://github.com/SHENTongfei/EpiCENSUS-revision` (`results/preds/`). We hope the manuscript is now suitable for publication in Frontiers in Immunology.

Sincerely,

Tongfei Shen
On behalf of all authors
School of Information Science and Engineering, Qingdao Huanghai University, Qingdao, China
tianchi.lu@polyu.edu.hk
