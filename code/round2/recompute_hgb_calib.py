# -*- coding: utf-8 -*-
"""
EpiCENSUS R3 re-computation (all numbers computed, nothing hand-entered).

PART A -- HGB-emb baseline margin paired CI (VRC2 0.0019 / MyImm 0.0071):
  Re-train the embedding-fed HistGradientBoosting baseline exactly as
  C:/EpiPrev/code/run_baselines_vrc2_myimm.py (the script that produced the
  paper's unified_baselines_v2.json: HGB-emb VRC2=0.8898, MyImm=0.8526).
  Verify the reproduced AUROC, verify sample alignment against the paired P3
  predictions, then compute paired DeLong + 2000-resample bootstrap CI of
  (EpiCENSUS - HGB-emb) on the held-out sets.

PART B -- Calibration-ratio sweep (10/20/30/40%):
  Re-run the P3 protocol of C:/EpiPrev/code/_final_p3.py on CPU, varying only
  the target-calibration fraction fi (10/20/30/40%), reporting held-out AUROC.
  Pretrained net is fit ONCE per seed and reused across ratios so ratio is the
  only variable. Both P3 and scratch are reported.

Outputs: recompute_results.json
"""
import os, json, math, time, warnings, argparse
import numpy as np
warnings.filterwarnings("ignore")

HERE = os.path.dirname(os.path.abspath(__file__))
RECOMP = HERE
D = "C:/EpiPrev/data"
RES = "C:/EpiPrev/results"
TOWERS = ["prot_t5_xl", "esm2_650M", "esm2_150M", "esm2_35M", "ankh_base", "esm2_3B"]
AA = "ACDEFGHIKLMNPQRSTVWY"
GROUPS = {"hydro": "AILMFWV", "polar": "NQST", "pos": "KRH", "neg": "DE", "arom": "FWY"}


# ---------------------------------------------------------------- helpers
def auroc(y, s):
    y = np.asarray(y).astype(int); s = np.asarray(s).astype(float)
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    if n1 == 0 or n0 == 0: return float("nan")
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s), float); ss = s[order]; i = 0
    while i < len(s):
        j = i
        while j < len(s) and ss[j] == ss[i]: j += 1
        ranks[order[i:j]] = (i + j - 1) / 2.0 + 1
        i = j
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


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
    (v10_1, v01_1), (v10_2, v01_2) = _v_components(y, s1, s2)
    a1 = float(v10_1.mean()); a2 = float(v10_2.mean())
    assert abs(a1 - auroc(y, s1)) < 1e-9 and abs(a2 - auroc(y, s2)) < 1e-9
    n1, n0 = len(v10_1), len(v01_1)
    Lp = v10_1 - v10_2; Ln = v01_1 - v01_2
    var = Lp.var(ddof=1) / n1 + Ln.var(ddof=1) / n0
    delta = a1 - a2; z = delta / math.sqrt(var)
    return dict(auc1=a1, auc2=a2, delta=delta, z=z, D_chi2=z * z,
                p=math.erfc(abs(z) / math.sqrt(2)), se=math.sqrt(var),
                ci95_normal=(delta - 1.96 * math.sqrt(var), delta + 1.96 * math.sqrt(var)),
                n1=n1, n0=n0)


def boot_delta_ci(y, s1, s2, B=2000, seed=42):
    y = np.asarray(y).astype(int); pos = np.where(y == 1)[0]; neg = np.where(y == 0)[0]
    rng = np.random.default_rng(seed); deltas = np.empty(B)
    for b in range(B):
        idx = np.concatenate([rng.choice(pos, len(pos), True), rng.choice(neg, len(neg), True)])
        deltas[b] = auroc(y[idx], np.asarray(s1)[idx]) - auroc(y[idx], np.asarray(s2)[idx])
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return dict(point=auroc(y, s1) - auroc(y, s2), lo=float(lo), hi=float(hi), B=B, seed=seed)


def ld(p): return np.asarray(np.load(p, allow_pickle=False)["arr"], dtype=np.float32)
def zsc(X): return ((X - X.mean(0)) / (X.std(0) + 1e-8)).astype(np.float32)
def load_concat(base):
    return np.concatenate([zsc(ld(os.path.join(base, t, "embeddings.npz"))) for t in TOWERS], 1).astype(np.float32)


def bio_feat(seqs):
    n = len(seqs); aac = np.zeros((n, 20)); grp = np.zeros((n, len(GROUPS))); extra = np.zeros((n, 5))
    for i, s in enumerate(seqs):
        L = max(len(s), 1)
        for c in s:
            if c in AA: aac[i, AA.index(c)] += 1 / L
            for gi, (gn, ch) in enumerate(GROUPS.items()):
                if c in ch: grp[i, gi] += 1 / L
        extra[i, 0] = L / 50; extra[i, 1] = sum(1 for c in s if c in "KRH") / L
        extra[i, 2] = sum(1 for c in s if c in "DE") / L
        extra[i, 3] = sum(1 for c in s if c in "AILMFWV") / L
        extra[i, 4] = sum(1 for c in s if c in "FWY") / L
    return np.concatenate([aac, grp, extra], 1).astype(np.float32)


# ---------------------------------------------------------------- data
def load_data():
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


# ================================================================ PART A
def part_a(out):
    from sklearn.ensemble import HistGradientBoostingClassifier
    t0 = time.time()
    (seqs_h, Yh, Bh), (seqs_v, Yv, Bv), (seqs_m, Ym, Bm) = load_data()
    rng = np.random.RandomState(42)
    ft_v = rng.choice(len(Yv), int(0.2 * len(Yv)), replace=False)
    ti_v = np.setdiff1d(np.arange(len(Yv)), ft_v)
    ft_m = rng.choice(len(Ym), int(0.2 * len(Ym)), replace=False)
    ti_m = np.setdiff1d(np.arange(len(Ym)), ft_m)

    print("[A] loading six-tower embeddings + bio ...", flush=True)
    Ev = load_concat(D + "/vrc2_embeddings/vrc2")
    Em = load_concat(D + "/myimm_embeddings/myimm")
    Fh = bio_feat(seqs_h); Fv = bio_feat(seqs_v); Fm = bio_feat(seqs_m)
    shift = np.abs(Fh.mean(0) - Fv.mean(0)) / (Fh.std(0) + Fv.std(0) + 1e-8)
    kb = shift <= np.quantile(shift, 0.90)
    Xv = np.concatenate([Ev, Fv[:, kb]], 1).astype(np.float32)
    Xm = np.concatenate([Em, Fm[:, kb]], 1).astype(np.float32)

    # paired predictions (EpiCENSUS P3 vs scratch), same held-out sets
    P = np.load(os.path.join(HERE, "..", "_review3_data", "results_preds_e2_paired_p3_scratch.npz"))

    res = {"method": "re-train run_baselines_vrc2_myimm.py HGB-emb (6-tower emb+bio, 20% train/80% test, "
                     "HistGradientBoostingClassifier(max_iter=200, random_state=42)); paired DeLong "
                     "(Sun&Xu 2014) + 2000 stratified paired bootstrap on held-out",
           "n_towers": len(TOWERS), "towers": TOWERS, "kb_bio_feats": int(kb.sum())}
    for name, X, Bf, Bt, Ytest, fi, ti, pref in [
        ("VRC2", Xv, Bv, Bv, Yv, ft_v, ti_v, "vrc2"),
        ("MyImm", Xm, Bm, Bm, Ym, ft_m, ti_m, "myimm"),
    ]:
        print("[A] training HGB-emb %s (train=%d test=%d) ..." % (name, len(fi), len(ti)), flush=True)
        hgb = HistGradientBoostingClassifier(max_iter=200, random_state=42)
        hgb.fit(X[fi], Bf[fi])
        p_hgb = hgb.predict_proba(X[ti])[:, 1]
        auc_hgb = auroc(Bt[ti], p_hgb)

        y_bin = P[pref + "_y_bin"]; y_true = P[pref + "_y_true"]; p3 = P[pref + "_p3"]
        ids = P[pref + "_ids"]
        # sample alignment check: reproduced labels on ti must equal paired npz y_bin
        aligned_ybin = bool(len(y_bin) == len(ti) and np.array_equal(Bt[ti].astype(int), y_bin.astype(int)))
        aligned_ytrue = bool(len(y_true) == len(ti) and np.allclose(Ytest[ti], y_true, atol=1e-5))
        auc_p3 = auroc(y_bin, p3)
        entry = dict(
            n_test=len(ti), n_train=len(fi),
            hgb_emb_auc_reproduced=round(auc_hgb, 6),
            hgb_emb_auc_paper=0.8898 if name == "VRC2" else 0.8526,
            epicensus_p3_auc_from_paired=np.round(auc_p3, 6).item() if hasattr(np.round(auc_p3, 6), "item") else float(auc_p3),
            epicensus_auc_paper=0.8917 if name == "VRC2" else 0.8597,
            margin_paper=0.0019 if name == "VRC2" else 0.0071,
            margin_reproduced=round(auc_p3 - auc_hgb, 6),
            sample_alignment_ybin=aligned_ybin, sample_alignment_ytrue=aligned_ytrue,
            ids_head=[str(x) for x in ids[:3]],
        )
        if aligned_ybin and aligned_ytrue:
            # paired on identical held-out subjects, same order
            dl = delong(y_bin, p3, p_hgb)
            bs = boot_delta_ci(y_bin, p3, p_hgb)
            entry["paired_delong"] = {k: (float(v) if not isinstance(v, tuple) else [float(x) for x in v])
                                      for k, v in dl.items()}
            entry["paired_bootstrap"] = bs
            print("[A] %s HGB-emb AUC=%.4f (paper %.4f) P3=%.4f margin=%.4f  "
                  "DeLong p=%.3g bootCI=(%.4f,%.4f)" %
                  (name, auc_hgb, entry["hgb_emb_auc_paper"], auc_p3,
                   entry["margin_reproduced"], dl["p"], bs["lo"], bs["hi"]), flush=True)
        else:
            entry["paired_delong"] = None
            entry["note"] = "sample order mismatch between reproduced ti and paired npz; paired CI not computed"
            print("[A] %s HGB-emb AUC=%.4f paper %.4f; ALIGNMENT FAILED (ybin=%s ytrue=%s)" %
                  (name, auc_hgb, entry["hgb_emb_auc_paper"], aligned_ybin, aligned_ytrue), flush=True)
        res[name] = entry
    res["elapsed_s"] = round(time.time() - t0, 1)
    out["part_a_hgb_margin_ci"] = res


# ================================================================ PART B
def part_b(out, ratios, seeds):
    import torch, torch.nn as nn, torch.nn.functional as F
    DEV = torch.device("cpu")
    t0 = time.time()
    torch.set_num_threads(max(1, os.cpu_count() or 4))
    (seqs_h, Yh, Bh), (seqs_v, Yv, Bv), (seqs_m, Ym, Bm) = load_data()
    print("[B] loading towers for P3 sweep ...", flush=True)
    Th = {t: zsc(ld(os.path.join(D, "hfc_embeddings/hfc", t, "embeddings.npz"))) for t in TOWERS}
    Tv = {t: zsc(ld(os.path.join(D, "vrc2_embeddings/vrc2", t, "embeddings.npz"))) for t in TOWERS}
    Tm = {t: zsc(ld(os.path.join(D, "myimm_embeddings/myimm", t, "embeddings.npz"))) for t in TOWERS}
    Fh = bio_feat(seqs_h); Fv = bio_feat(seqs_v); Fm = bio_feat(seqs_m)
    shift = np.abs(Fh.mean(0) - Fv.mean(0)) / (Fh.std(0) + Fv.std(0) + 1e-8)
    kb = shift <= np.quantile(shift, 0.90)
    Xh = np.concatenate([Th[t] for t in TOWERS] + [Fh[:, kb]], 1).astype(np.float32)
    Xv = np.concatenate([Tv[t] for t in TOWERS] + [Fv[:, kb]], 1).astype(np.float32)
    Xm = np.concatenate([Tm[t] for t in TOWERS] + [Fm[:, kb]], 1).astype(np.float32)

    def build_net(d_in, h=256, drop=0.35):
        return nn.Sequential(nn.Linear(d_in, h), nn.ReLU(), nn.Dropout(drop),
                             nn.Linear(h, 128), nn.ReLU(), nn.Dropout(drop * 0.5),
                             nn.Linear(128, 64), nn.ReLU(), nn.Linear(64, 1)).to(DEV)

    def train_pre(net, epochs=250, lr=5e-4, bs=4096):
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-3)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
        Xt = torch.tensor(Xh, device=DEV); yt = torch.tensor(Bh, dtype=torch.float32, device=DEV).view(-1, 1)
        for ep in range(epochs):
            net.train(); perm = torch.randperm(len(Xt), device=DEV)[:bs]
            loss = F.binary_cross_entropy_with_logits(net(Xt[perm]), yt[perm])
            opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        net.eval()

    def train_ft(net, X, y, epochs=100, lr=1e-4):
        opt = torch.optim.AdamW(net.parameters(), lr=lr, weight_decay=1e-3)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
        Xt = torch.tensor(X, device=DEV); yt = torch.tensor(y, dtype=torch.float32, device=DEV).view(-1, 1)
        for ep in range(epochs):
            net.train(); opt.zero_grad()
            loss = F.binary_cross_entropy_with_logits(net(Xt), yt)
            loss.backward(); opt.step(); sched.step()
        net.eval()

    def shrink_perturb(net, lam=0.7, sigma=0.05):
        with torch.no_grad():
            for p in net.parameters():
                p.mul_(lam).add_(torch.randn_like(p) * sigma)

    def predict(net, X):
        net.eval()
        with torch.no_grad():
            return net(torch.tensor(X, device=DEV)).cpu().numpy().ravel()

    # pretrain once per seed (independent of ratio), store state_dict
    print("[B] pretraining %d net(s) on HFC (shared across ratios) ..." % len(seeds), flush=True)
    pretrained = []
    for sd in seeds:
        torch.manual_seed(sd)
        net = build_net(Xh.shape[1]); train_pre(net)
        pretrained.append({k: v.clone() for k, v in net.state_dict().items()})
        print("[B]   pretrain seed=%d done (%.1f min)" % (sd, (time.time() - t0) / 60), flush=True)

    res = {"method": "P3 protocol of _final_p3.py on CPU: HFC pretrain(250ep)->shrink_perturb(0.7/0.05)"
                     "->target calibration fi->held-out; ratio = calibration fraction fi; "
                     "net pretrained once/seed and reused so ratio is the only variable",
           "ratios": ratios, "seeds": list(seeds), "pretrain_epochs": 250, "ft_epochs": 100,
           "note": "CPU single-thread-safe; absolute AUROC may differ slightly from 5-seed GPU ensemble "
                   "reported in paper; trend across ratios is the deliverable."}
    for ext, X, B, Y in [("VRC2", Xv, Bv, Yv), ("MyImm", Xm, Bm, Ym)]:
        res[ext] = {}
        for r in ratios:
            rng = np.random.RandomState(42)
            n_cal = max(int(r * len(B)), 10)
            fi = rng.choice(len(B), n_cal, replace=False)
            ti = np.setdiff1d(np.arange(len(B)), fi)
            yte = B[ti].astype(int)
            p3s, scrs = [], []
            for k, sd in enumerate(seeds):
                torch.manual_seed(sd)
                # P3
                net = build_net(X.shape[1]); net.load_state_dict(pretrained[k])
                shrink_perturb(net, 0.7, 0.05)
                train_ft(net, X[fi], B[fi])
                p3s.append(predict(net, X[ti]))
                # scratch (same init seed, no pretrain)
                torch.manual_seed(sd)
                net2 = build_net(X.shape[1]); train_ft(net2, X[fi], B[fi])
                scrs.append(predict(net2, X[ti]))
            ens = np.mean(p3s, 0); scr = np.mean(scrs, 0)
            res[ext][str(r)] = dict(ratio=r, n_cal=n_cal, n_test=len(ti),
                                    auROC_p3=round(auroc(yte, ens), 6),
                                    auROC_scratch=round(auroc(yte, scr), 6),
                                    delta_p3_minus_scratch=round(auroc(yte, ens) - auroc(yte, scr), 6))
            print("[B] %s ratio=%.0f%% n_cal=%d held=%d P3=%.4f scratch=%.4f d=%+.4f (%.1f min)" %
                  (ext, r * 100, n_cal, len(ti), auroc(yte, ens), auroc(yte, scr),
                   auroc(yte, ens) - auroc(yte, scr), (time.time() - t0) / 60), flush=True)
    res["elapsed_s"] = round(time.time() - t0, 1)
    out["part_b_calibration_sweep"] = res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["a", "b", "all"], default="all")
    ap.add_argument("--ratios", default="0.1,0.2,0.3,0.4")
    ap.add_argument("--seeds", default="0,1,2")
    ap.add_argument("--out", default=os.path.join(RECOMP, "recompute_results.json"),
                    help="separate output file so concurrent PART A/B runs do not overwrite each other")
    args = ap.parse_args()
    outpath = args.out
    out = json.load(open(outpath, encoding="utf-8")) if os.path.exists(outpath) else {}
    if args.part in ("a", "all"):
        part_a(out)
        json.dump(out, open(outpath, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=float)
        print("[done] wrote part A ->", outpath, flush=True)
    if args.part in ("b", "all"):
        ratios = [float(x) for x in args.ratios.split(",")]
        seeds = [int(x) for x in args.seeds.split(",")]
        part_b(out, ratios, seeds)
        json.dump(out, open(outpath, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=float)
        print("[done] wrote part B ->", outpath, flush=True)


if __name__ == "__main__":
    main()
