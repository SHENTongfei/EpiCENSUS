# -*- coding: utf-8 -*-
"""Probe all local embedding caches: shape/dtype/n_seqs/dim, and label/pred npz keys."""
import os, json, glob
import numpy as np

ROOTS = {
    "ext_vrc7k_vrc": r"C:/EpiPrev/data/external/vrc7k/embeddings/vrc",
    "more_vrc": r"C:/EpiPrev/data/more_tower_embeddings/vrc",
    "more_myimm": r"C:/EpiPrev/data/more_tower_embeddings/myimm",
    "myimm_650": r"C:/EpiPrev/data/myimm_embeddings/myimm/esm2_650M",
    "hfc": r"C:/EpiPrev/data/hfc_embeddings",
    "vrc2_emb": r"C:/EpiPrev/data/vrc2_embeddings",
    "vrc_emb": r"C:/EpiPrev/data/vrc_embeddings",
    "emb_ext": r"C:/EpiPrev/data/embeddings_external",
}

def probe_npy(p):
    try:
        a = np.load(p, mmap_mode='r', allow_pickle=False)
        return {"shape": list(a.shape), "dtype": str(a.dtype)}
    except Exception as e:
        return {"error": repr(e)[:200]}

def probe_npz(p):
    try:
        d = np.load(p, allow_pickle=False)
        info = {}
        for k in d.files:
            a = d[k]
            info[k] = {"shape": list(a.shape), "dtype": str(a.dtype)}
            if a.ndim == 2 and a.shape[0] < 200000:
                s = np.asarray(a[:3], dtype=np.float64)
                info[k]["sample_row_mean"] = round(float(np.nanmean(s)), 5)
        return info
    except Exception as e:
        return {"error": repr(e)[:200]}

out = {}
for rname, root in ROOTS.items():
    if not os.path.isdir(root):
        out[rname] = {"MISSING_DIR": root}
        continue
    ent = {}
    for path in sorted(glob.glob(root + "/**/*", recursive=True)):
        rel = os.path.relpath(path, root).replace("\\", "/")
        if os.path.isdir(path):
            continue
        sz = os.path.getsize(path)
        if path.endswith(".npy"):
            ent[rel] = {"size": sz, **probe_npy(path)}
        elif path.endswith(".npz"):
            ent[rel] = {"size": sz, **probe_npz(path)}
        elif path.endswith(".json"):
            try:
                m = json.load(open(path, encoding="utf-8"))
                m2 = {k: v for k, v in m.items() if k != "ids"}
                if "ids" in m: m2["n_ids"] = len(m["ids"]); m2["ids_head"] = m["ids"][:2]
                ent[rel] = {"size": sz, "meta": m2}
            except Exception as e:
                ent[rel] = {"size": sz, "error": repr(e)[:200]}
        else:
            ent[rel] = {"size": sz}
    out[rname] = ent

# label / pred npz
EXTRA = {
    "label_vrc2": r"C:/EpiPrev/data/vrc2_immunoprev.npz",
    "label_myimm": r"C:/EpiPrev/data/myimm_sub15k.npz",
    "label_hfc": r"C:/EpiPrev/data/hfc_immunoprev_train.npz",
    "label_labels": r"C:/EpiPrev/data/labels.npz",
    "pred_paired": r"C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_review3_data/results_preds_e2_paired_p3_scratch.npz",
    "pred_ladder": r"C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_review3_data/results_preds_e2_tower_ladder.npz",
    "pred_externals": r"C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_review3_data/results_preds_final_externals_preds.npz",
}
for n, p in EXTRA.items():
    out[n] = probe_npz(p) if os.path.exists(p) else {"MISSING": p}

op = r"C:/Users/TS/WorkBuddy/2026-12-09-01-31-23/_recompute/probe_embeddings.json"
json.dump(out, open(op, "w", encoding="utf-8"), indent=2, ensure_ascii=False, default=str)
print("written", op)
