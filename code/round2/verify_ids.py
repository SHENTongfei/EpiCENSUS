# -*- coding: utf-8 -*-
"""Verify: (1) myimm six-tower embeddings all n=15000 aligned; (2) paired npz ids
mapping to split indices; (3) whether Bv[ti]==paired y_bin under rng42 split."""
import os, json
import numpy as np

D = "C:/EpiPrev/data"
TOWERS = ["prot_t5_xl", "esm2_650M", "esm2_150M", "esm2_35M", "ankh_base", "esm2_3B"]

out = {}

# 1) myimm six towers present & shapes
my = {}
for t in TOWERS:
    p = os.path.join(D, "myimm_embeddings/myimm", t, "embeddings.npz")
    a = np.load(p, allow_pickle=False)["arr"]
    my[t] = list(a.shape)
out["myimm_towers"] = my

# 2) paired npz ids + label check under rng42 20/80
P = np.load("C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_review3_data/results_preds_e2_paired_p3_scratch.npz")
dv = np.load(D + "/vrc2_immunoprev.npz", allow_pickle=True)
dm = np.load(D + "/myimm_sub15k.npz", allow_pickle=False)
Yv = dv["Y"].astype(np.float32); Ym = dm["Y"].astype(np.float32)
Bv = (Yv >= 0.01).astype(np.float32); Bm = (Ym >= np.quantile(Ym, 0.80)).astype(np.float32)
rng = np.random.RandomState(42)
ft_v = rng.choice(len(Yv), int(0.2 * len(Yv)), replace=False); ti_v = np.setdiff1d(np.arange(len(Yv)), ft_v)
ft_m = rng.choice(len(Ym), int(0.2 * len(Ym)), replace=False); ti_m = np.setdiff1d(np.arange(len(Ym)), ft_m)

for pref, B, Y, ti, n in [("vrc2", Bv, Yv, ti_v, len(Yv)), ("myimm", Bm, Ym, ti_m, len(Ym))]:
    yb = P[pref + "_y_bin"]; yt = P[pref + "_y_true"]; ids = P[pref + "_ids"]
    # Parse numeric index from ids like vrc2_XXXX / myi_XXXXX
    nums = []
    ok = True
    for s in ids:
        tail = str(s).split("_")[-1]
        try: nums.append(int(tail))
        except: ok = False; break
    entry = dict(n_ids=len(ids), ids_head=[str(x) for x in ids[:5]], ids_tail=[str(x) for x in ids[-3:]])
    if ok:
        nums = np.array(nums)
        entry["parsed_index_min"] = int(nums.min()); entry["parsed_index_max"] = int(nums.max())
        entry["ids_equal_ti"] = bool(np.array_equal(nums, ti))
        entry["ids_set_equal_ti"] = bool(set(nums.tolist()) == set(ti.tolist()))
        # try direct align: if ids are the actual ti indices, B[ids] should == y_bin
        if nums.max() < n:
            entry["B_by_ids_eq_ybin"] = bool(np.allclose(B[nums].astype(int), yb.astype(int)))
    entry["B_ti_eq_ybin"] = bool(np.array_equal(B[ti].astype(int), yb.astype(int)))
    entry["Y_ti_eq_ytrue"] = bool(np.allclose(Y[ti], yt, atol=1e-5))
    out[pref] = entry

op = "C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_recompute/verify_ids.json"
json.dump(out, open(op, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=str)
print("written", op)
