# -*- coding: utf-8 -*-
"""Read-only probe: check label/embedding alignment for the P3 calibration sweep."""
import os
import numpy as np

D = "C:/EpiPrev/data"
TOWERS = ["prot_t5_xl", "esm2_650M", "esm2_150M", "esm2_35M", "ankh_base", "esm2_3B"]

for f in ["hfc_immunoprev_train.npz", "vrc_immunoprev_train.npz",
          "vrc2_immunoprev.npz", "myimm_sub15k.npz"]:
    p = os.path.join(D, f)
    if not os.path.exists(p):
        print("FILE", f, "MISSING")
        continue
    d = np.load(p, allow_pickle=True)
    print("FILE", f)
    for k in d.files:
        a = d[k]
        print("  ", k, a.shape, a.dtype, "head=", repr(a[:2])[:160])

for base in ["hfc_embeddings/hfc", "vrc_embeddings/vrc",
             "vrc2_embeddings/vrc2", "myimm_embeddings/myimm"]:
    print("BASE", base)
    for t in TOWERS:
        p = os.path.join(D, base, t, "embeddings.npz")
        if not os.path.exists(p):
            print("  ", t, "MISSING")
            continue
        a = np.load(p, allow_pickle=False)["arr"]
        print("  ", t, a.shape, a.dtype, "finite=", bool(np.isfinite(a).all()))

# Are vrc_embeddings/vrc and vrc2_embeddings/vrc2 the same content?
for t in TOWERS:
    a = np.load(os.path.join(D, "vrc_embeddings/vrc", t, "embeddings.npz"))["arr"]
    b = np.load(os.path.join(D, "vrc2_embeddings/vrc2", t, "embeddings.npz"))["arr"]
    if a.shape == b.shape:
        print("VRC-PAIR", t, "maxabs=", float(np.abs(a - b).max()),
              "exact=", bool(np.array_equal(a, b)))
    else:
        print("VRC-PAIR", t, "SHAPE-DIFF", a.shape, b.shape)
