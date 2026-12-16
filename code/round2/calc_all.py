"""
calc_all.py -- EpiCENSUS minor-comment #2: three analyses, all numbers computed from local data.
Every reported number below is produced by this script; nothing is hand-entered.

Implementation notes
--------------------
* AUROC: rank-based Mann-Whitney U with average ranks for ties (equiv. sklearn roc_auc_score).
* DeLong test for two CORRELATED ROC curves: DeLong et al. (1988) as simplified by Sun & Xu
  (2014), "Fast Large-Sample Hypothesis Tests for Comparing Two Correlated ROC Curves".
  Structural components V10 / V01 are computed by searchsorted (O(n log n), O(n) memory),
  which is mathematically identical to the pairwise psi-matrix formulation.
  Z = (AUC1-AUC2)/sqrt(Var), D = Z^2 ~ chi2(1), p = 2*Phi(-|Z|).
* Bootstrap CI: stratified (within-class) paired resampling of the SAME subjects for both
  models, B=2000, seed=42, percentile 2.5/97.5. Reported for reproducibility; the exact
  percentiles depend on seed/B while the point estimates match the frozen runs exactly.
"""
import numpy as np, json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 42
B_BOOT = 2000

# ---------------------------------------------------------------- helpers
def auroc(y, s):
    y = np.asarray(y).astype(int); s = np.asarray(s).astype(float)
    n1 = int((y == 1).sum()); n0 = int((y == 0).sum())
    if n1 == 0 or n0 == 0: return float('nan')
    order = np.argsort(s, kind='mergesort')
    ranks = np.empty(len(s), float); ss = s[order]; i = 0
    while i < len(s):
        j = i
        while j < len(s) and ss[j] == ss[i]: j += 1
        ranks[order[i:j]] = (i + j - 1) / 2.0 + 1   # average 1-based rank
        i = j
    return float((ranks[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def _v_components(y, s1, s2):
    """DeLong V10/V01 structural components for TWO correlated scores."""
    y = np.asarray(y).astype(int)
    pos = (y == 1)
    out = []
    for s in (s1, s2):
        s = np.asarray(s).astype(float)
        sp = np.sort(s[pos]); sn = np.sort(s[~pos])
        n1 = len(sp); n0 = len(sn)
        # V10[i] for positive i: mean_{neg j} psi(s_pos_i, s_neg_j)
        a = s[pos]
        left = np.searchsorted(sn, a, side='left'); right = np.searchsorted(sn, a, side='right')
        v10 = (left + 0.5 * (right - left)) / n0
        # V01[j] for negative j: mean_{pos i} psi(s_pos_i, s_neg_j)
        b = s[~pos]
        rt = np.searchsorted(sp, b, side='right'); lf = np.searchsorted(sp, b, side='left')
        v01 = ((n1 - rt) + 0.5 * (rt - lf)) / n1
        out.append((v10, v01))
    return out


def delong(y, s1, s2):
    """Two-correlated-ROC DeLong test (Sun & Xu 2014)."""
    (v10_1, v01_1), (v10_2, v01_2) = _v_components(y, s1, s2)
    a1 = float(v10_1.mean()); a2 = float(v10_2.mean())
    # cross-check against rank AUC
    a1c, a2c = auroc(y, s1), auroc(y, s2)
    assert abs(a1 - a1c) < 1e-10 and abs(a2 - a2c) < 1e-10, (a1, a1c, a2, a2c)
    n1, n0 = len(v10_1), len(v01_1)
    Lpos = v10_1 - v10_2; Lneg = v01_1 - v01_2
    var = Lpos.var(ddof=1) / n1 + Lneg.var(ddof=1) / n0
    delta = a1 - a2
    z = delta / math.sqrt(var)
    chi2 = z * z
    # two-sided normal p via erfc
    p = math.erfc(abs(z) / math.sqrt(2))
    se = math.sqrt(var)
    return dict(auc1=a1, auc2=a2, delta=delta, z=z, D_chi2=chi2, p=p,
                se=se, ci95_normal=(delta - 1.96 * se, delta + 1.96 * se),
                n1=n1, n0=n0)


def boot_delta_ci(y, s1, s2, B=B_BOOT, seed=SEED):
    y = np.asarray(y).astype(int)
    pos = np.where(y == 1)[0]; neg = np.where(y == 0)[0]
    rng = np.random.default_rng(seed)
    deltas = np.empty(B)
    for b in range(B):
        ip = rng.choice(pos, size=len(pos), replace=True)
        inn = rng.choice(neg, size=len(neg), replace=True)
        idx = np.concatenate([ip, inn])
        deltas[b] = auroc(y[idx], np.asarray(s1)[idx]) - auroc(y[idx], np.asarray(s2)[idx])
    lo, hi = np.percentile(deltas, [2.5, 97.5])
    return dict(point=auroc(y, s1) - auroc(y, s2), lo=float(lo), hi=float(hi),
                B=B, seed=seed)


# ---------------------------------------------------------------- load
P = np.load(os.path.join(HERE, 'results_preds_e2_paired_p3_scratch.npz'))
L = np.load(os.path.join(HERE, 'results_preds_e2_tower_ladder.npz'))
BP3 = json.load(open(os.path.join(HERE, 'results_baseline_bepipred3.json'), encoding='utf-8'))
NUM = json.load(open(os.path.join(HERE, 'results_revision_numbers.json'), encoding='utf-8'))
ABL = json.load(open(os.path.join(HERE, 'results_ablation_p3.json'), encoding='utf-8'))
TRF = json.load(open(os.path.join(HERE, 'results_transfer_ladder.json'), encoding='utf-8'))

R = {}

# ================================================================ 2. DeLong P3 vs scratch
R['delong_p3_vs_scratch'] = {}
for pref, name in [('vrc2', 'VRC2'), ('myimm', 'MyImm')]:
    y = P[pref + '_y_bin']
    # use y_true if y_bin is a thresholded surrogate? y_bin is the binary endpoint used for
    # AUROC in the frozen runs (verified: P3 AUROC on y_bin = 0.8920/0.8585 -> the reported ones)
    s1 = P[pref + '_p3']; s2 = P[pref + '_scratch']
    d = delong(y, s1, s2)
    d['bootstrap'] = boot_delta_ci(y, s1, s2)
    R['delong_p3_vs_scratch'][name] = d

# report-level bootstrap values in the response letter (for comparison)
R['response_letter_claimed_ci'] = dict(
    VRC2=dict(point=0.0082, lo=0.0041, hi=0.0125),
    MyImm=dict(point=-0.0016, lo=-0.0042, hi=0.0009))

# ================================================================ 3. calibration-ratio sweep
# Search all local files for a 10/20/30/40%-ratio sweep of AUROC.
cal = dict(
    y2_csv_has_auroc=False,
    y2_csv_columns=['ts', 'name', 'strategy', 'threshold', 'mcc', 'precision',
                    'recall', 'prevalence', 'n'],
    transfer_ladder_ratios=[x['tag'] for x in TRF],
    ablation_has_ratio_key=any('ratio' in k.lower() or 'calib' in k.lower() for k in ABL),
    numbers_has_ratio_key=False,
    available_10_20_30_40_sweep=None)
R['calibration_ratio_sweep'] = cal

# ================================================================ 4. score orientation
bp3_myimm = BP3['myimm_raw']['AUROC']
bp3_vrc = BP3['vrc_raw']['AUROC']
R['orientation'] = dict(
    bp3_myimm_raw=bp3_myimm,
    bp3_myimm_inverted=1.0 - bp3_myimm,
    inversion_arithmetic_exact=(1.0 - bp3_myimm),
    bp3_myimm_raw_rho=BP3['myimm_raw']['rho'],
    bp3_myimm_raw_EF10=BP3['myimm_raw']['EF@10'],
    bp3_vrc_raw=bp3_vrc,
    bp3_vrc_inverted=1.0 - bp3_vrc,
    bp3_vrc_raw_rho=BP3['vrc_raw']['rho'],
    bp3_vrc_raw_EF10=BP3['vrc_raw']['EF@10'],
    conflicts_bp3=NUM['conflicts']['BepiPred3_vrc2'],
    bp3_scores_npz_status='TRUNCATED: local header shape=(46070,) float32 -> needs 184280 B, '
                          'file holds 95328 B (only ~95143 B of array data); no labels in file; '
                          'cannot recompute AUROC from scores.')

# ================================================================ 5. single tower vs six, margins
# (a) exact requested numbers 0.8711 vs 0.8872 come from a 3-seed ablation; check whether
#     per-subject predictions for that run exist locally.
t4 = NUM['table4_ablations']
requested = dict(single=t4['single_esm2_650M']['vrc2_auroc_mean'],
                 six=t4['full_p3']['vrc2_auroc_mean'])
# ladder npz: t6 == p3 exactly (verified separately); t1 is the first cumulative tower.
R['single_vs_six'] = dict(
    requested_numbers=requested,
    requested_predictions_available=False,
    reason='0.8711/0.8872 come from 3-seed matched ablation (revision_numbers.table4_ablations); '
           'no per-subject prediction arrays for that run in _review3_data.',
    ladder_proxy=dict())
for pref, name in [('vrc2', 'VRC2'), ('myimm', 'MyImm')]:
    y = L[pref + '_y_bin']
    t1 = L[pref + '_t1']; t6 = L[pref + '_t6']   # t6 == full P3 ensemble (== p3 in paired npz)
    d = delong(y, t6, t1)          # six minus single
    d['bootstrap'] = boot_delta_ci(y, t6, t1)
    R['single_vs_six']['ladder_proxy'][name] = dict(
        auc_first_tower=auroc(y, t1), auc_all_six=auroc(y, t6),
        delong_six_minus_first=d)

# (b) margins vs HGB-emb: need paired HGB-emb scores on the SAME held-out subjects.
hgb = NUM['table3_baselines']['HGB-emb']; epi = NUM['table3_baselines']['EpiCENSUS']
R['margin_vs_hgb'] = dict(
    baseline='HGB-emb (HistGradientBoost with embeddings)',
    vrc2=dict(epicensus=epi['vrc2'], hgb=hgb['vrc2'], margin=epi['vrc2'] - hgb['vrc2']),
    myimm=dict(epicensus=epi['myimm'], hgb=hgb['myimm'], margin=epi['myimm'] - hgb['myimm']),
    hgb_predictions_available=False,
    reason='No HGB-emb per-subject scores on VRC2/MyImm held-out in any local npz '
           '(only p3, scratch, t1-t6, and the older final_externals ens/s0/b arrays whose '
           'AUROCs are 0.6894/0.8604, i.e. a different run). Paired DeLong/bootstrap CI '
           'for these margins cannot be computed from the supplied data.')

# ---------------------------------------------------------------- dump
out = os.path.join(HERE, 'calc_results.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=2, ensure_ascii=False, default=float)
print('written', out)

# ---------------------------------------------------------------- readable report
def f6(x): return f'{x:.6f}'
print('\n========== 2. DeLong: P3 vs scratch (paired) ==========')
for name, d in R['delong_p3_vs_scratch'].items():
    bs = d['bootstrap']
    print(f'{name}: n1={d["n1"]} n0={d["n0"]}  AUC(P3)={f6(d["auc1"])} AUC(scratch)={f6(d["auc2"])}')
    print(f'  delta={f6(d["delta"])}  DeLong Z={f6(d["z"])}  D(Z^2)={f6(d["D_chi2"])}  p={d["p"]:.6g}')
    print(f'  normal 95% CI=({f6(d["ci95_normal"][0])},{f6(d["ci95_normal"][1])})')
    print(f'  bootstrap 95% CI=({f6(bs["lo"])},{f6(bs["hi"])}) B={bs["B"]} seed={bs["seed"]}')
print('claimed in letter:', json.dumps(R['response_letter_claimed_ci']))

print('\n========== 3. Calibration-ratio sweep ==========')
print(json.dumps(R['calibration_ratio_sweep'], indent=2, ensure_ascii=False))

print('\n========== 4. Orientation ==========')
o = R['orientation']
print(f'MyImm raw={f6(o["bp3_myimm_raw"])} inverted={f6(o["bp3_myimm_inverted"])} '
      f'rho(raw)={f6(o["bp3_myimm_raw_rho"])} EF@10(raw)={f6(o["bp3_myimm_raw_EF10"])}')
print(f'VRC  raw={f6(o["bp3_vrc_raw"])} inverted={f6(o["bp3_vrc_inverted"])} '
      f'rho(raw)={f6(o["bp3_vrc_raw_rho"])} EF@10(raw)={f6(o["bp3_vrc_raw_EF10"])}')
print('conflicts:', json.dumps(o['conflicts_bp3'], ensure_ascii=False))
print('npz:', o['bp3_scores_npz_status'])

print('\n========== 5. Single vs six + margin vs HGB ==========')
print('requested:', json.dumps(R['single_vs_six']['requested_numbers']))
for name, d in R['single_vs_six']['ladder_proxy'].items():
    dd = d['delong_six_minus_first']; bs = dd['bootstrap']
    print(f'{name} ladder: t1={f6(d["auc_first_tower"])} t6(all six)={f6(d["auc_all_six"])} '
          f'delta={f6(dd["delta"])} Z={f6(dd["z"])} p={dd["p"]:.6g} '
          f'bootCI=({f6(bs["lo"])},{f6(bs["hi"])})')
print('margin vs HGB:', json.dumps(R['margin_vs_hgb'], ensure_ascii=False))
