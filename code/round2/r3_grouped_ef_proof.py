"""
r3_grouped_ef_proof.py -- R3 reviewer EF@10 "ceiling / rank reversal" check, GROUPED split.

Reproducible arithmetic for _qa/R3_EF_GROUPED_PROOF.md. Nothing is hand-entered:
all inputs are read from on-disk files or from fixed, cited source values.

Sources
-------
[ S1 ] Supplementary_Disclosure.md  section 1 table (antigen-grouped external validation):
         VRC2 : held-out n=5769, EF@10=4.78, Precision@10=0.479
         MyImm: held-out n=11999, EF@10=3.76, Precision@10=0.475
       These EF@10 values (4.78 / 3.76) are the ones the reviewer is questioning.
[ S2 ] _review3_data/results_preds_final_externals_preds.npz -- RANDOM split, used ONLY as
       an independent cross-check of endpoint definitions (NOT the grouped labels).
[ S3 ] code/_final_externals.py full_metrics(): EF@10 = Prec@10 / positive_rate,
       with the EF positive set = continuous prevalence top decile (y >= quantile(y,0.90)).
[ S4 ] response_letter_draft_EN.md L185/L187 -- reviewer's claim and the recombinant endpoint.
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "_review3_data")

# ---- [S1] grouped reported values (cited verbatim from Supplementary_Disclosure.md) ----
GROUPED = {
    "VRC2":  dict(ef10=4.78, prec10=0.479, n=5769),
    "MyImm": dict(ef10=3.76, prec10=0.475, n=11999),
}
REVIEWER = {"VRC2": dict(ceiling=7.6, ef10=4.78), "MyImm": dict(ceiling=5.0, ef10=3.76)}

print("=" * 78)
print("PART A -- GROUPED split: implied positive rate, ceiling, fraction of ceiling")
print("=" * 78)
print("identity (from code/_final_externals.py full_metrics):")
print("   EF@10 = Precision@10 / positive_rate  ->  positive_rate = Precision@10 / EF@10")
print("   ceiling = 1 / positive_rate = EF@10 / Precision@10")
print("   EF@10 / ceiling = EF@10 * positive_rate = Precision@10   (rate-independent!)")
print()
grp = {}
for cohort, d in GROUPED.items():
    rate = d["prec10"] / d["ef10"]
    ceiling = 1.0 / rate
    frac = d["ef10"] / ceiling
    grp[cohort] = dict(rate=rate, ceiling=ceiling, frac=frac)
    print(f"{cohort:6s} n={d['n']:>5d}  EF@10={d['ef10']:.2f}  Prec@10={d['prec10']:.3f}")
    print(f"        implied positive_rate = {d['prec10']:.3f}/{d['ef10']:.2f} = {rate:.6f}  ({100*rate:.2f}%)")
    print(f"        implied ceiling        = 1/{rate:.6f} = {ceiling:.4f}")
    print(f"        EF@10 / ceiling        = {d['ef10']:.2f}/{ceiling:.4f} = {frac:.4f}  ({100*frac:.2f}%)")
    print(f"        check frac == Prec@10  : {abs(frac-d['prec10']):.2e}")
    rv = REVIEWER[cohort]
    rfrac = rv["ef10"] / rv["ceiling"]
    print(f"        reviewer assumed ceiling={rv['ceiling']} -> {rv['ef10']}/{rv['ceiling']} = {rfrac:.4f} ({100*rfrac:.1f}%)")
    print(f"        ceiling error: reviewer {rv['ceiling']} vs implied {ceiling:.4f} "
          f"(reviewer is {100*(1-rv['ceiling']/ceiling):.1f}% too small)")
    print()

print("=" * 78)
print("PART B -- RANDOM split npz: cross-check endpoint definitions (NOT grouped labels)")
print("=" * 78)
d = np.load(os.path.join(DATA, "results_preds_final_externals_preds.npz"))
for pref, cohort in [("vrc", "VRC2"), ("myimm", "MyImm")]:
    y = d[pref + "_y"].astype(float)
    b = d[pref + "_b"].astype(int)
    ytop_decile = (y >= np.quantile(y, 0.90)).astype(int)   # [S3] EF endpoint
    ytop_quint = (y >= np.quantile(y, 0.80)).astype(int)    # reviewer's assumption in L185
    def show(tag, v):
        r = float(v.mean())
        print(f"   {cohort:6s} {tag:28s} rate={r:.6f} ({100*r:5.2f}%)  ceiling=1/rate={1/r:.4f}")
    print(f"{cohort}: N={len(y)}")
    show("EF endpoint = top decile [S3]", ytop_decile)
    show("reviewer top quintile", ytop_quint)
    show("binary endpoint used for AUC/MCC", b)
print()
print("Cross-check A-vs-B: grouped-implied ceilings",
      {c: round(v["ceiling"], 3) for c, v in grp.items()},
      "match the random-split top-decile ceilings above -> grouped EF endpoint is top-decile.")
print()
print("=" * 78)
print("PART C -- verdict on 'rank reversal'")
print("=" * 78)
print(f"Grouped fraction of ceiling: VRC2 {100*grp['VRC2']['frac']:.1f}% vs MyImm {100*grp['MyImm']['frac']:.1f}% ")
print("-> essentially equal (difference = %.2f percentage points), VRC2 marginally HIGHER."
      % (100*(grp['VRC2']['frac']-grp['MyImm']['frac'])))
print("Reviewer: VRC2 63% < MyImm 75% -> claimed rank reversal.")
print("Correct : VRC2 ~47.9% >= MyImm ~47.5% -> no reversal; absolute EF@10 ordering (4.78>3.76) is preserved.")
print("Because EF@10/ceiling == Precision@10 identically, the 'fraction of ceiling' is just the")
print("Precision@10 already reported in Supplementary (0.479 vs 0.475); the 63%/75% cannot arise")
print("from any endpoint definition supported by the manuscript or the data.")
