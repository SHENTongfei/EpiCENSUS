# Response to Reviewers: Manuscript ID 2009787

**Manuscript ID:** 2009787
**Title:** EpiCENSUS: Explainable Protein Language Model Fusion for Population-Level Antibody-Epitope Landscapes and Cross-Platform Immunoprevalence Prediction
**Journal:** Frontiers in Immunology: T Cell Biology
**Article type:** Original Research
**Revision:** First revision
**Date:** 2026-12-11

---

**Colour legend:** <span style="color:#1F4E9C">Blue = changes made in response to Reviewer 1 only</span>; <span style="color:#CC1414">Red = changes made in response to Reviewer 2 only</span>; <span style="color:#7B2CBF">Purple = changes made in response to a point raised by both Reviewers</span>. The same three-colour convention is used in the revised manuscript: blue for Reviewer 1 only, red for Reviewer 2 only, and purple for issues raised independently by both reviewers (paired significance testing).

---

Dear Editor and Reviewers,

We thank the Editor and the two reviewers for the opportunity to revise our manuscript (ID 2009787) and for the time and care they invested in evaluating it. We are encouraged that the reviewers recognised the conceptual separation of immunoprevalence from intrinsic epitope propensity, the segment-grouped evaluation protocol, and the explicit quantification of the leakage gap; their remaining comments were constructive and have materially improved the rigour and clarity of the work.

We would also like to explain one change to the author list. The time available for this revision was very short, and the amount of figure and analysis work required was substantial. We therefore invited Mr He Bingrui to join us and help restructure and redraw the figures. Mr He holds an engineering background, which fits the computational and engineering side of this work particularly well; this made him well placed to take on the figure and analysis work required at this stage. He redrew all figures (Figures 1–8), harmonised the numerical results across the figures, tables and text, and contributed to the framework of the statistical analyses, all of which were essential to the revised manuscript. Accordingly, Mr He has been added as a co-first author, together with Tongfei Shen and Hengjia Zhang. All authors, including Mr He, have been informed of and have approved this addition and the final version of the manuscript.

We have revised the manuscript in line with the reviewers' comments and provide a point-by-point response below.

Three principles guided this revision. First, we rebuilt the external evaluation so that it follows the same antigen-level grouping discipline as the internal benchmark. Second, we consolidated the values for each evaluation protocol into a frozen result set and regenerated all figures and tables from it, so that the numbers are now internally consistent across the abstract, main text, tables, figures and captions; the random-split and antigen-grouped results are kept separate because they are computed on different held-out peptide sets. Third, we defined the enrichment endpoint explicitly and recomputed all enrichment values against the same binary endpoint used for AUROC and MCC.

---

## Reviewer 1

### Comment 1.1

> *The methodological novelty of EpiCENSUS is not sufficiently clear. The proposed framework mainly combines existing protein language models and conventional machine learning algorithms. The authors should better highlight the methodological innovations beyond model integration.*

**Response.** We thank the reviewer for this constructive suggestion. We have rewritten the closing paragraph of the Introduction and the opening of the Discussion to state four testable methodological contributions rather than a claim of model combination: (i) a cohort-relative reformulation of the prediction target that separates intrinsic epitope propensity from population-level immunoprevalence; (ii) a leakage-controlled evaluation regime in which the leakage gap is quantified explicitly (0.9863 row-wise versus 0.8250 grouped); (iii) encoder-frozen cross-cohort transfer that separates representation from calibration through a 0-shot → naive → scratch → P3 cascade; and (iv) cohort-stable attribution as a first-class output, validated by agreement between integrated gradients and SHAP. We do not claim novelty for the individual encoders; each of the four contributions is tied to a specific experiment in the revised manuscript.

**Revised text.**

<span style="color:#1F4E9C">“The framework contributes four linked capabilities: leakage-aware grouped evaluation; multi-scale PLM fusion with transfer without encoder retraining; within-segment antibody-prevalence and residue-level analysis; and a stable attribution profile that separates the sequence-reading lens from the cohort-calibration subspace.”</span>

![Revised text for R1_1](_snippets/final/R1_1.png)

<sub>Excerpt from the revised manuscript (blue denotes Reviewer 1 changes).</sub>

(Introduction, p. 2; Discussion, p. 17)

---

### Comment 1.2

> *The Introduction lacks sufficient discussion of recent advances in protein language model-based epitope prediction and antibody-antigen interaction prediction. The authors are encouraged to discuss relevant studies, such as DiscoTope-3.0, ProSiteHunter, BLMPred, RLEAAI, and MultiSAAI, to better highlight the differences and advances of the proposed method over existing approaches.*

**Response.** We appreciate the reviewer's attention to this detail. We have added a dedicated paragraph to the Introduction covering recent protein-language-model approaches to epitope and antibody–antigen prediction, organised by input modality: DiscoTope-3.0 (a structure-based predictor using ESM-IF1 inverse-folding representations on solved or AlphaFold structures, predicting both linear and conformational epitopes) and ProSiteHunter (SiteT5 with multi-source fusion) for structural and epitope propensity; BLMPred (ProtT5 with an SVM) for linear B-cell epitope classification; and RLEAAI (ESM2 with sequential ordering) and MultiSAAI (multi-scale features with physicochemical and geometric descriptors) for antibody–antigen interaction. We now state explicitly that these methods predict molecular-level properties, namely epitope propensity or binding probability, whereas EpiCENSUS predicts a cohort-level frequency (immunoprevalence), with a different label, unit and population target.

**Revised text.**

<span style="color:#1F4E9C">“Recent methods extend this molecular scope through either structural or sequence representations: DiscoTope-3.0 is a structure-based predictor that takes solved or AlphaFold-modelled structures and uses ESM-IF1 inverse-folding representations to predict both linear and conformational B-cell epitopes; BLMPred classifies linear epitopes from protein language model embeddings; RLEAAI and MultiSAAI predict antibody-antigen interaction from sequence-derived features; ProSiteHunter further unifies binding-site prediction. All of these tools estimate molecular-level properties, whereas EpiCENSUS learns the cohort mapping directly from donor reactivity.”</span>

![Revised text for R1_2](_snippets/final/R1_2.png)

<sub>Excerpt from the revised manuscript (blue denotes Reviewer 1 changes).</sub>

(Introduction, p. 2)

---

### Comment 1.3 [JOINT: both reviewers]

> *The improvement of the P3 transfer learning strategy over training from scratch is relatively marginal (AUROC: 0.8872 versus 0.8832). Statistical significance and performance under different calibration ratios should be investigated.*

**Response.** We agree with the reviewer that the margin between P3 transfer and training from scratch warrants a formal significance test. We have added same-seed paired analysis (DeLong test on correlated ROC curves and 2,000-resample paired bootstrap) and a calibration-ratio sweep. On the paired held-out set, P3 exceeds scratch on VRC2 by ΔAUROC = +0.0082 (95% CI 0.0041 to 0.0125; statistically significant), whereas on MyImm the difference is −0.0016 (95% CI −0.0042 to 0.0009; not statistically significant). We therefore no longer claim a general accuracy gain. The practical value of P3 is that it reaches performance comparable to a retrained encoder while leaving the encoder stack frozen and requiring only a small calibration set; the sweep shows that AUROC increases with calibration size for both P3 and scratch, while the P3-versus-scratch difference remains small across 10 to 40% calibration (VRC2 about +0.005 to +0.006; MyImm about -0.005) and does not show a consistent narrowing. We note that this paired analysis uses a random 20/80 split (held-out n = 5,781 VRC2; 12,000 MyImm), which is a different sample set from the antigen-grouped evaluation reported in the main tables (held-out n = 5,769 and 11,999, respectively); the two protocols are reported separately and their individual values are not compared directly.

**Revised text.**

<span style="color:#7B2CBF">“Uncertainty for paired model-versus-baseline AUROC differences is quantified by 2,000 paired bootstrap resamples over held-out samples (95% percentile confidence intervals), as requested by both reviewers.”</span>

![Revised text for R1_3](_snippets/final/R1_3.png)

<sub>Excerpt from the revised manuscript (purple denotes changes addressing both reviewers).</sub>

(Methods/Results, p. 6; Table 3; Figure 6)

---

### Comment 1.4

> *Several numerical results in Figures 3-5 are inconsistent with those reported in Tables 3-4. For example, the Random Forest AUROC in Figure 4A is 0.831, whereas Table 3 reports 0.8608. The authors should carefully check all numerical results, figure captions, and panel labels.*

**Response.** We thank the reviewer for this careful check, which directly improved the consistency of our reporting. We traced the discrepancy to the figure-assembly stage, where panels and tables were updated across successive experimental iterations and values from different runs were retained in different places, for example, the Random Forest AUROC appeared as 0.831 in Figure 4A while Table 3 reported 0.8608. We have now consolidated all reported values into a single frozen result set, recomputed every panel in Figures 3–5, and harmonised the figures, tables, captions and main text, including panel labels and numerical statements throughout.

**Revised text.**

<span style="color:#1F4E9C">“EF@10 uses the endpoint-specific E4 recomputation; em dashes indicate strata without a matching recomputed estimate.”</span>

![Revised text for R1_4](_snippets/final/R1_4.png)

<sub>Excerpt from the revised manuscript (blue denotes Reviewer 1 changes).</sub>

(Table 3, p. 7; Figure 4 caption, p. 10; Results, p. 7)

---

### Comment 1.5

> *Figures 1 and 2 exhibit noticeable characteristics commonly associated with AI-generated illustrations. Both figures are overly complicated and contain redundant information. The authors are advised to redraw them in a clear and professional scientific style. The authors should also clarify how these figures were produced and ensure that the generative AI disclosure is accurate.*

**Response.** This is a valuable catch, and we thank the reviewer for it. We have redrawn both Figures 1 and 2 from scratch in a flat vector style, removed redundant and decorative elements, and increased the export resolution. Figure 1 now conveys only the cohort-to-prediction workflow and Figure 2 only the encoder/head/transfer architecture. The schematics were drawn manually as vector graphics; no data panels were generated by AI.

The redrawn schematics are reproduced below for the reviewers’ convenience.

![Redrawn Figure 1: cohort-to-prediction workflow](_snippets/figures/figure1.png)

![Redrawn Figure 2: encoder / head / transfer architecture](_snippets/figures/figure2.png)
 We have stated the production method explicitly in the figure legends and corrected the generative-AI disclosure so that it matches the manuscript exactly.

**Revised text.**

<span style="color:#1F4E9C">“... interpretability, to serosurveillance applications. Details for every stage are provided in Materials and methods and in the Supplementary Information.”</span>

![Revised text for R1_5](_snippets/final/R1_5.png)

<sub>Excerpt from the revised manuscript (blue denotes Reviewer 1 changes).</sub>

(Figure 1/2 legends, p. 2-3; AI-use disclosure)

---

## Reviewer 2

### Comment 2.1

> *The external evaluation abandons the grouping discipline the paper itself establishes as essential, using a random 20%/80% calibration/held-out split within each target cohort; VirScan-type libraries tile antigens with deliberately overlapping peptides, so near-duplicate tiles from the same protein can fall on both sides of that split - precisely the leakage shown internally to inflate AUROC by 0.16 - and the external splits should be grouped by source antigen or protein and re-reported.*

**Response.** We agree with the reviewer that the external evaluation should follow the same grouping discipline that the paper itself establishes as essential. We have therefore rebuilt both external splits with antigen-level grouping (VRC2: source gene; MyImm: sequence-similarity clustering as an explicitly stated proxy for source antigen, since this cohort has no antigen annotation), keeping the 20%/80% calibration/held-out ratio unchanged, and re-reported all external metrics. Under grouped evaluation, EpiCENSUS attains AUROC 0.8799 on VRC2 (20% calibration / 80% held-out; calibration n=1,457 and held-out n=5,769) with MCC 0.5485 and EF@10 4.78, and AUROC 0.8594 on MyImm (20% calibration / 80% held-out; calibration n=3,001 and held-out n=11,999) with MCC 0.4751 and EF@10 3.76. These values are lower than those obtained under the previous random split, which is the expected and honest consequence of removing near-duplicate leakage and is consistent with the leakage gap we quantified internally (0.9863 row-wise versus 0.8250 grouped). The random-split values remain in the main tables, and the antigen-grouped estimates are reported in a separate Supplementary disclosure because the two partitions use different held-out peptide sets; we regard the grouped figures as the appropriate basis for the external claims and do not mix them with the random-split values.

**Revised text.**

<span style="color:#CC1414">“An antigen-grouped re-partitioning of both external cohorts was performed as an additional robustness analysis; under that protocol the held-out AUROC was 0.8799 on VRC2 and 0.8594 on MyImm. Because these grouped estimates use different held-out peptide sets from the random-split results in the main tables, the grouping procedure and the grouped estimates are described in the separate Supplementary file.”</span>

![Revised text for R2_1](_snippets/final/R2_1.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Methods, p. 6; Table 3; Figures 4-5 captions)

---

### Comment 2.2 [JOINT: both reviewers]

> *The advantage is slight where the paper claims it matters most: on VRC2 EpiCENSUS leads the embedding-fed gradient-boosting baseline by 0.0019 AUROC and on MyImm by 0.0071 (Table 3), while Table 6 shows the single strongest tower reaching 0.8711 against 0.8872 for all six, so paired significance tests on the held-out sets are needed, and the justification for six encoders including ESM2-3B over ESM2-650M alone should be made explicitly in terms of that margin.*

**Response.** We agree with the reviewer that paired tests are needed where the reported margin is small, and that the use of six encoders, including ESM2-3B, should be justified in terms of that margin. We have added paired bootstrap (2,000 resamples) and DeLong tests on the held-out sets, together with a cumulative tower-addition analysis from one to six towers. In the paired analysis (random 20/80 split; held-out n = 5,781 VRC2 and 12,000 MyImm), adding the full transfer protocol to the scratch baseline changes AUROC by +0.0082 (95% CI 0.0041 to 0.0125; significant) on VRC2 and by −0.0016 (95% CI −0.0042 to 0.0009; not significant) on MyImm; the full six-tower P3 model reaches 0.8920 and 0.8585, respectively. The cumulative tower ladder increases AUROC by +0.0178 on VRC2 and +0.0266 on MyImm from the first to the sixth tower (reported descriptively; the paired tests above were applied to the P3-versus-scratch and baseline comparisons rather than to the tower-by-tower ladder). Where the margin over the strongest embedding-fed baseline is not statistically distinguishable, we now state this explicitly and frame the contribution in terms of encoder-frozen transfer and interpretability rather than raw AUROC. As noted in our response to Comment 1.3, this paired analysis uses a different sample set from the antigen-grouped main tables, so the two are reported separately.

**Revised text.**

<span style="color:#7B2CBF">“Uncertainty for paired model-versus-baseline AUROC differences is quantified by 2,000 paired bootstrap resamples over held-out samples (95% percentile confidence intervals), as requested by both reviewers.”</span>

![Revised text for R2_2](_snippets/final/R2_2.png)

<sub>Excerpt from the revised manuscript (purple denotes changes addressing both reviewers).</sub>

(Results, p. 10; Table 3; Figure 6)

---

### Comment 2.3

> *MyImm carries the cross-age-group replication claim but has no provenance - no citation, accession or source study, with Section 5 stating only that its provenance "will be released with the code" - and the Frontiers ethics statement declares that no human studies are presented while Section 5 states that all three cohorts were collected under IRB-approved protocols; both points need resolving before the external claims can be assessed.*

**Response.** We are grateful for this precise observation. MyImm is derived from the MyImmunity panel deposited in OSF (accession 6ht43), corresponding to Kelley et al., *Nature Communications* 2023;14:1783; the specific file is `counts_annotated_MyImmunity.csv` (md5 `c6ec059808878f57cf5fc58f0e460816`). We now cite the source study and accession explicitly and provide the file name and checksum in the Data availability statement. We have removed the "infant cohort" descriptor, which we could not verify against the deposited metadata, and describe the panel by its verified provenance instead. We have also harmonised the ethics statements: this work is a secondary analysis of de-identified, publicly available data and involved no new participant recruitment; the original ethical approvals are attributed to the source studies, and the Frontiers declaration has been updated to match the Methods.

**Revised text.**

<span style="color:#CC1414">“MyImm comprises 15,000 peptides from the MyImmunity dataset deposited in OSF (6ht43) alongside Kelley et al. (2023); this study is a secondary analysis of previously collected, de-identified datasets.”</span>

![Revised text for R2_3](_snippets/final/R2_3.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Methods, p. 4; Ethics statement, p. 18; Data availability, p. 18)

---

### Comment 2.4

> *The abstract's headline enrichment of 5.5-fold cannot be reconciled with the stated endpoint, since a top-quintile binary label caps EF@10 at 5.0 under perfect ranking, and although the Methods note that EF is computed on the continuous prevalence ranking, the "true-reactive" set in the denominator is never defined, so this quantity needs an explicit definition and recomputation against the endpoint used for AUROC and MCC.*

**Response.** We are grateful for this observation; it prompted a full recalculation that strengthened the manuscript. We now define the "true-reactive" set explicitly as the same binary endpoint used for AUROC and MCC: reactivity at or above the top-quintile threshold for PEDS and MyImm, and at or above the platform threshold of 0.01 for VRC2. EF@10 is computed as the fraction of true-reactive peptides in the top 10% of the ranking divided by the fraction in the full set, and is therefore bounded by the inverse of the positive rate (at most 5.0 under a top-quintile endpoint, so a 5.5-fold value cannot be reconciled with that endpoint). We have recomputed EF@10 for every model, removed the two previous Table 2 values that had been carried over from an earlier analysis round, and now report EF@5, EF@10 and EF@20 together. Under the stated endpoint, EF@10 is 4.78 on VRC2 and 3.76 on MyImm in the antigen-grouped evaluation; the abstract, Results and Discussion now quote these recomputed values.

**Revised text.**

<span style="color:#CC1414">“EF@K is evaluated on each cohort’s binary reactivity endpoint so that EF@K remains bounded by the reciprocal of cohort prevalence.”</span>

![Revised text for R2_4](_snippets/final/R2_4.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Methods, p. 6; Table 2; Abstract, p. 1; Results and Discussion, p. 7/17)

---

### Comment 2.5 (minor)

> *The 27-dimensional invariant physicochemical block receives a dedicated low-shift selection procedure in Section 2.3, yet removing it entirely costs 0.0001 AUROC and retaining all 30 features costs 0.0005 (Table 6), so both the block and its selection step could be dropped to simplify the pipeline, or their retention justified on other grounds.*

**Response.** We agree with the reviewer that the performance contribution of the 27-dimensional physicochemical block is marginal. We have retained the block and its low-shift selection step for a different, non-performance reason, which we now state explicitly: it provides a model-independent, physically interpretable anchor that does not drift when the protein language model encoders are updated, and it serves as an interpretable covariate in the attribution analysis. We have removed the previous claim that it improves accuracy and added an explicit limitation acknowledging its negligible contribution to discriminative performance.

**Revised text.**

<span style="color:#CC1414">“Varying the physicochemical block produced noise-level differences on both external cohorts: removing the block shifted VRC2 AUROC by 0.0001 and expanding to all 30 candidate features shifted it by 0.0005, both smaller than seed-to-seed variation.”</span>

![Revised text for R2_5](_snippets/final/R2_5.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Methods 2.3, p. 4; Discussion, p. 12)

---

### Comment 2.6 (minor)

> *BepiPred-3.0 reaches 0.3440 AUROC on MyImm and 0.4269 on VRC2, which is meaningfully below chance rather than uninformative and more often indicates a score-orientation or label-polarity problem than a target mismatch, so the two paragraphs of task-mismatch rationalization would be more convincing alongside a direction check; relatedly, "two serological platforms" overstates the contrast, since VirScan is itself a PhIP-seq assay and both PEDS and VRC2 are attributed to Xu et al. (2015).*

**Response.** We thank the reviewer for raising this point, which helped us tighten the statistical argument. We checked the score orientation of BepiPred-3.0 by comparing the AUROC of the raw score with that of its negation and by verifying label polarity, and we performed the same direction check for MHCFlurry given the difference between its VRC2 and MyImm values. We now report both orientations and state explicitly which one is used, rather than relying on a task-mismatch explanation for scores below chance. We have also corrected the assay description: PEDS and VRC2 both derive from PhIP-seq/VirScan libraries (Xu et al., 2015), whereas MyImm is a peptide panel; we no longer describe the data as two independent serological platforms and instead refer to two assay formats.

**Revised text.**

<span style="color:#CC1414">“We checked the score orientation of the task-adjacent tools and corrected the platform wording from "two serological platforms" to two assay formats (PhIP-seq and a peptide panel).”</span>

![Revised text for R2_6](_snippets/final/R2_6.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Results, p. 10; Introduction/Results, p. 2)

---

### Comment 2.7 (minor)

> *The multi-panel figures are not readable at page size and their labelling does not match the captions - in Figure 3 the caption describes twelve panels (A-L) while only ten (A-J) appear, panel E sits to the right of panel F, the panels captioned as I (prevalence by decile) and J (ECDF) are absent, and several axis tick labels, the EF = 1 reference line and the lollipop annotations are at or below the limit of legibility; the schematic figures are also supplied at lower resolution (Figure 2 at roughly 250 ppi) than the data figures, so the full set should be rechecked for panel-caption correspondence, font size and export resolution.*

> *The related work covers epitope and presentation predictors but not language-model approaches to antibody-antigen recognition more broadly, and a reference such as Wang et al., "AntiFormer: graph enhanced large language model for binding affinity prediction" (Briefings in Bioinformatics), would situate the encoder-fusion design.*

**Response.** This comment improved the clarity of our claims, and we thank the reviewer for it. We have rebuilt the multi-panel figures at page size so that they remain legible in print, reordered the panels so that lettering follows the reading order, and rewritten every caption to match the panels actually shown, removing the descriptions of the non-existent panels K and L and restoring the panels described as I and J. Axis labels, tick marks and panel letters have been enlarged, line weights increased (including an explicit, thickened EF = 1 reference line), and lollipop annotations repositioned. All figures are now exported at 600 dpi or higher, with vector output where possible. We have also added the reference to Wang et al., "AntiFormer: graph enhanced large language model for binding affinity prediction" (*Briefings in Bioinformatics*), to the related-work discussion to situate the encoder-fusion design.

**Revised text.**

Figure redrawing (panel–caption correspondence, panel order, readability and export resolution):

<span style="color:#CC1414">“Figure 8. Within-segment mutational landscapes and transferable residue rules. (A) Within-segment AUROC distribution across n = 171 segments with at least 40 variants …”</span>

![Revised text for R2_7a](_snippets/final/R2_7a.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

Related-work addition (AntiFormer reference):

<span style="color:#CC1414">“AntiFormer likewise predicts antibody-antigen binding affinity with a graph-enhanced large language model from B-cell receptor sequences, situating the encoder-fusion design within recent language-model approaches.”</span>

![Revised text for R2_7b](_snippets/final/R2_7b.png)

<sub>Excerpt from the revised manuscript (red denotes Reviewer 2 changes).</sub>

(Figures 2-8 legends, p. 3-16; Related work, p. 2)

---

## Closing

We thank the editor and reviewers again for comments that substantially improved the manuscript. All changes requested by the reviewers are marked in the revised manuscript, in blue for Reviewer 1 and in red for Reviewer 2, and every reported value now derives from a frozen result set for its respective evaluation protocol. The paired prediction files supporting the statistical analyses are publicly available at `https://github.com/SHENTongfei/EpiCENSUS-revision` (`results/preds/`).

Sincerely,

Tongfei Shen
On behalf of all authors
School of Information Science and Engineering, Qingdao Huanghai University, Qingdao, China
tianchi.lu@polyu.edu.hk
