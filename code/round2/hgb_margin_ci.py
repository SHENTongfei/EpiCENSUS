# -*- coding: utf-8 -*-
"""
HGB-emb baseline re-train + paired margin CI (EpiCENSUS - HGB-emb).

Protocol is copied EXACTLY from C:/EpiPrev/code/run_baselines_vrc2_myimm.py,
which produced C:/EpiPrev/results/unified_baselines_v2.json
(paper HGB-emb VRC2=0.8897678799, MyImm=0.8526466627):
  - six mean-pooled PLM towers, per-tower z-scored, concatenated
  - 27 "stable" bio features (shift <= 90th pct vs HFC)
  - Bv=(Y>=0.01), Bm=(Y>=quantile(Y,.80))
  - RandomState(42) 20% calibration / 80% held-out
  - HistGradientBoostingClassifier(max_iter=200, random_state=42)
EpiCENSUS scores come from the per-sample paired npz (P3/t6), whose ids are the
identical held-out indices (verified in verify_ids.json).
Paired DeLong (Sun & Xu 2014) and 2000 stratified paired bootstrap resamples.
No numbers are hard-coded except the paper reference values for comparison.
"""
import os, json, math, time, gc, warnings
import numpy as np
warnings.filterwarnings("ignore")
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score

HERE = os.path.dirname(os.path.abspath(__file__))
D = "C:/EpiPrev/data"
PAIRED = os.path.join(HERE, "..", "_review3_data", "results_preds_e2_paired_p3_scratch.npz")
LADDER = os.path.join(HERE, "..", "_review3_data", "results_preds_e2_tower_ladder.npz")
TOWERS = ["prot_t5_xl", "esm2_650M", "esm2_150M", "esm2_35M", "ankh_base", "esm2_3B"]
AA20 = "ACDEFGHIKLMNPQRSTVWY"
GROUPS = {"hydro": "AILMFWV", "polar": "NQST", "pos": "KRH", "neg": "DE", "arom": "FWY"}
PAPER = {"VRC2": dict(hgb=0.8898, epi=0.8917, margin=0.0019),
         "MyImm": dict(hgb=0.8526, epi=0.8597, margin=0.0071)}


def ld(p):
    return np.asarray(np.load(p, allow_pickle=False)["arr"], dtype=np.float32)


def zsc(X):
    return ((X - X.mean(0)) / (X.std(0) + 1e-8)).astype(np.float32)


def load_concat(base):
    return np.concatenate([zsc(ld(os.path.join(base, t, "embeddings.npz"))) for t in TOWERS], 1).astype(np.float32)


def bio_feat(seqs):
    n = len(seqs)
    aac = np.zeros((n, 20)); grp = np.zeros((n, len(GROUPS))); extra = np.zeros((n, 5))
    for i, s in enumerate(seqs):
        L = max(len(s), 1)
        for c in s:
            if c in AA20:
                aac[i, AA20.index(c)] += 1.0 / L
            for gi, (_, ch) in enumerate(GROUPS.items()):
                if c in ch:
                    grp[i, gi] += 1.0 / L
        extra[i, 0] = L / 50.0
        extra[i, 1] = sum(1 for c in s if c in "KRH") / L
        extra[i, 2] = sum(1 for c in s if c in "DE") / L
        extra[i, 3] = sum(1 for c in s if c in "AILMFWV") / L
        extra[i, 4] = sum(1 for c in s if c in "FWY") / L
    return np.concatenate([aac, grp, extra], 1).astype(np.float32)


def auroc(y, s):
    """Mann-Whitney AUROC with mid-ranks for ties (sklearn-equivalent)."""
    y = np.asarray(y).astype(int); s = np.asarray(s).astype(float)
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    order = np.argsort(s, kind="mergesort"); ranks = np.empty(len(s), float)
    ss = s[order]; i = 0
    while i < len(s):
        j = i
        while j < len(s) and ss[j] == ss[i]:
            j += 1
        ranks[order[i:j]] = (i + j - 1) / 2.0 + 1.0
        i = j
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def _v_components(y, s1, s2):
    y = np.asarray(y).astype(int); pos = (y == 1); out = []
    for s in (s1, s2):
        s = np.asarray(s).astype(float)
        sp = np.sort(s[pos]); sn = np.sort(s[~pos]); n1 = len(sp); n0 = len(sn)
        a = s[pos]
        left = np.searchsorted(sn, a, "left"); right = np.searchsorted(sn, a, "right")
        v10 = (left + 0.5 * (right - left)) / n0
        b = s[~pos]
        rt = np.searchsorted(sp, b, "right"); lf = np.searchsorted(sp, b, "left")
        v01 = ((n1 - rt) + 0.5 * (rt - lf)) / n1
        out.append((v10, v01))
    return out


def delong(y, s1, s2):
    """DeLong paired test; s1=EpiCENSUS, s2=HGB; returns CI for AUC1-AUC2."""
    (v10_1, v01_1), (v10_2, v01_2) = _v_components(y, s1, s2)
    a1 = float(v10_1.mean()); a2 = float(v10_2.mean())
    assert abs(a1 - auroc(y, s1)) < 1e-9 and abs(a2 - auroc(y, s2)) < 1e-9
    n1, n0 = len(v10_1), len(v01_1)
    Lp = v10_1 - v10_2; Ln = v01_1 - v01_2
    var = Lp.var(ddof=1) / n1 + Ln.var(ddof=1) / n0
    delta = a1 - a2; z = delta / math.sqrt(var)
    return dict(auc_epi=a1, auc_hgb=a2, margin=delta, se=math.sqrt(var), z=z,
                p=math.erfc(abs(z) / math.sqrt(2)),
                ci95=(delta - 1.96 * math.sqrt(var), delta + 1.96 * math.sqrt(var)),
                n_pos=n1, n_neg=n0)


def boot_delta_ci(y, s1, s2, B=2000, seed=42):
    y = np.asarray(y).astype(int)
    pos = np.where(y == 1)[0]; neg = np.where(y == 0)[0]
    rng = np.random.default_rng(seed)
    s1 = np.asarray(s1); s2 = np.asarray(s2)
    deltas = np.empty(B, dtype=float)
    for b in range(B):
        idx = np.concatenate([rng.choice(pos, len(pos), True), rng.choice(neg, len(neg), True)])
        deltas[b] = auroc(y[idx], s1[idx]) - auroc(y[idx], s2[idx])
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return dict(margin=auroc(y, s1) - auroc(y, s2), lo=float(lo), hi=float(hi),
                B=B, seed=seed, boot_se=float(deltas.std(ddof=1)))


def load_labels():
    dh = np.load(D + "/hfc_immunoprev_train.npz", allow_pickle=False)
    seqs_h = [str(s) for s in dh["seqs"]]; Yh = dh["Y"].astype(np.float32)
    Bh = (Yh >= np.quantile(Yh, 0.80)).astype(np.float32)
    dv = np.load(D + "/vrc2_immunoprev.npz", allow_pickle=True)
    seqs_v = [str(s) for s in dv["seqs"]]; Yv = dv["Y"].astype(np.float32)
    Bv = (Yv >= 0.01).astype(np.float32)
    dm = np.load(D + "/myimm_sub15k.npz", allow_pickle=False)
    seqs_m = [str(s) for s in dm["seqs"]]; Ym = dm["Y"].astype(np.float32)
    Bm = (Ym >= np.quantile(Ym, 0.80)).astype(np.float32)
    return (seqs_h, Yh, Bh), (seqs_v, Yv, Bv), (seqs_m, Ym, Bm)


def main():
    t0 = time.time()
    (seqs_h, Yh, Bh), (seqs_v, Yv, Bv), (seqs_m, Ym, Bm) = load_labels()
    Fh = bio_feat(seqs_h)
    # exact paper kb computation: |mean(Fh)-mean(Fv)|/(std(Fh)+std(Fv)+1e-8)
    Fv_all = bio_feat(seqs_v)
    shift = np.abs(Fh.mean(0) - Fv_all.mean(0)) / (Fh.std(0) + Fv_all.std(0) + 1e-8)
    kb = shift <= np.quantile(shift, 0.90)

    # IMPORTANT: the paper script draws VRC2 and MyImm calibration indices from
    # ONE shared RandomState(42): the VRC2 draw advances the RNG before MyImm.
    rng = np.random.RandomState(42)

    P = np.load(PAIRED, allow_pickle=False)
    L = np.load(LADDER, allow_pickle=False)
    out = {
        "protocol": ("Exact re-run of C:/EpiPrev/code/run_baselines_vrc2_myimm.py HGB-emb: "
                     "6 mean-pooled towers z-scored + 27 stable bio features; "
                     "ONE shared RandomState(42) draws VRC2 then MyImm 20% calibration / 80% held-out; "
                     "HistGradientBoostingClassifier(max_iter=200, random_state=42)."),
        "towers": TOWERS,
        "n_towers": len(TOWERS),
        "n_bio_features": int(kb.sum()),
        "embedding_path_vrc2": D + "/vrc2_embeddings/vrc2/*/embeddings.npz",
        "embedding_path_myimm": D + "/myimm_embeddings/myimm/*/embeddings.npz",
        "paired_epi_source": "results_preds_e2_paired_p3_scratch.npz (P3 == tower_ladder t6)",
        "paired_test": "stratified paired bootstrap B=2000 seed=42 + paired DeLong (Sun&Xu 2014)",
        "python_env": "C:/Users/TS/.conda/envs/EpiPrev/python.exe",
    }

    for name, seqs, Y, B, emb_base, pref in [
        ("VRC2", seqs_v, Yv, Bv, D + "/vrc2_embeddings/vrc2", "vrc2"),
        ("MyImm", seqs_m, Ym, Bm, D + "/myimm_embeddings/myimm", "myimm"),
    ]:
        fi = rng.choice(len(Y), int(0.2 * len(Y)), replace=False)
        ti = np.setdiff1d(np.arange(len(Y)), fi)
        E = load_concat(emb_base)
        F = bio_feat(seqs)
        X = np.concatenate([E, F[:, kb]], 1).astype(np.float32)
        del E, F
        gc.collect()

        hgb = HistGradientBoostingClassifier(max_iter=200, random_state=42)
        hgb.fit(X[fi], B[fi])
        p_hgb = hgb.predict_proba(X[ti])[:, 1]
        auc_hgb = float(roc_auc_score(B[ti].astype(int), p_hgb))
        assert abs(auc_hgb - auroc(B[ti], p_hgb)) < 1e-10

        y_bin = P[pref + "_y_bin"].astype(int)
        y_true = P[pref + "_y_true"].astype(float)
        p3 = P[pref + "_p3"].astype(float)
        p3_lad = L[pref + "_t6"].astype(float)
        ids = P[pref + "_ids"]
        nums = np.array([int(str(s).split("_")[-1]) for s in ids])
        align = dict(
            ids_equal_heldout_indices=bool(np.array_equal(nums, ti)),
            y_bin_equal=bool(np.array_equal(B[ti].astype(int), y_bin)),
            y_true_equal=bool(np.allclose(Y[ti], y_true, atol=1e-5)),
            p3_equals_ladder_t6=bool(np.allclose(p3, p3_lad, atol=1e-6)),
        )
        auc_p3 = float(roc_auc_score(y_bin, p3))

        entry = dict(
            n_train=len(fi), n_test=len(ti), n_pos=int(y_bin.sum()), n_neg=int((1 - y_bin).sum()),
            hgb_auc_reproduced=round(auc_hgb, 6),
            hgb_auc_paper=round(PAPER[name]["hgb"], 4),
            hgb_delta_vs_paper=round(auc_hgb - PAPER[name]["hgb"], 6),
            epicensus_p3_auc_from_paired=round(auc_p3, 6),
            epicensus_auc_paper=round(PAPER[name]["epi"], 4),
            epi_delta_vs_paper=round(auc_p3 - PAPER[name]["epi"], 6),
            margin_reproduced=round(auc_p3 - auc_hgb, 6),
            margin_paper=round(PAPER[name]["margin"], 4),
            alignment=align,
            # held-out is the exact complement of the 20% calibration set
            # (5781 = 7226-1445; int(0.8*7226)=5780 is only a rounding artifact)
            full_heldout_not_subset=bool(align["ids_equal_heldout_indices"] and len(ti) == len(Y) - len(fi)),
        )
        if all(align[k] for k in ("ids_equal_heldout_indices", "y_bin_equal", "y_true_equal", "p3_equals_ladder_t6")):
            entry["paired_delong"] = delong(y_bin, p3, p_hgb)
            entry["paired_bootstrap"] = boot_delta_ci(y_bin, p3, p_hgb)
        else:
            entry["paired_delong"] = None
            entry["paired_bootstrap"] = None
            entry["note"] = "alignment failed; paired CI not computed"
        np.save(os.path.join(HERE, "hgb_scores_%s.npy" % pref), p_hgb)
        out[name] = entry
        print("[%s] HGB=%.6f (paper %.4f, d=%+.6f) EpiCENSUS(P3)=%.6f (paper %.4f) "
              "margin=%.6f (paper %.4f) DeLong95=%s boot95=(%.4f,%.4f) align=%s" %
              (name, auc_hgb, PAPER[name]["hgb"], auc_hgb - PAPER[name]["hgb"], auc_p3,
               PAPER[name]["epi"], auc_p3 - auc_hgb, PAPER[name]["margin"],
               tuple(round(v, 5) for v in entry["paired_delong"]["ci95"]) if entry["paired_delong"] else None,
               entry["paired_bootstrap"]["lo"] if entry["paired_bootstrap"] else float("nan"),
               entry["paired_bootstrap"]["hi"] if entry["paired_bootstrap"] else float("nan"),
               align), flush=True)
        del X, hgb, p_hgb
        gc.collect()

    out["elapsed_s"] = round(time.time() - t0, 1)
    op = os.path.join(HERE, "hgb_margin_results.json")
    json.dump(out, open(op, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=float)
    print("WROTE", op, "(%.1f s)" % out["elapsed_s"], flush=True)


if __name__ == "__main__":
    main()
