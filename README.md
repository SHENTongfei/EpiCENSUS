# EpiCENSUS: Reproducible Analysis Repository

This repository contains the complete reproducibility layer for **EpiCENSUS**, a protein-language-model-driven framework for peptide immunoprevalence estimation and epitope-prioritized serosurveillance.

The repository intentionally contains the analysis code, configuration, environment specifications, baseline implementations, result summaries, provenance records, and data/model acquisition instructions. It does **not** contain the manuscript source or PDF. It also does not redistribute large embedding matrices, cohort-sensitive raw files, or third-party model weights whose redistribution terms are controlled by their original providers.

## Repository map

```text
code/                  Analysis, evaluation, auditing, and utility scripts
baselines_repo/        Reproducible baseline source code and configuration
results/               Small machine-readable result summaries and tables
data_metadata/         Public-data metadata and small input manifests
data_manifest/         SHA256 inventory of excluded large/private/third-party files
ENV_RECIPE.md          Environment and dependency notes
REBUILD_SPEC.md        End-to-end reconstruction specification
REPRO_PARAMS.json      Frozen experiment parameters
MATERIALS_INDEX.md     Provenance and materials index
HANDOFF.md             Operational handoff and known constraints
outputs/               Reserved for regenerated outputs
```

The manuscript source is deliberately excluded from this public repository. The code and metadata are sufficient to identify the exact inputs, checkpoints, split logic, model configurations, and output products required for reconstruction.

## Reproducibility status

The final validated manuscript analysis reported:

- Internal PEDS AUROC: **0.8615**
- External VRC2 AUROC: **0.8917**
- External MyImm AUROC: **0.8597**
- Within-segment DMS landscape median AUROC: **0.9271**
- Final manuscript PDF: 27 pages
- Citation validation: 141 unique cited keys, 0 invalid keys
- Final LaTeX build: 0 errors, 0 undefined references, 0 BibTeX warnings

These values are audit targets, not a substitute for rerunning the pipeline. Any regenerated result must be checked against the frozen split, seed, preprocessing, and calibration protocol described below.

## Reproduction SOP

### 1. Clone the repository

```bash
git clone https://github.com/SHENTongfei/EpiCENSUS.git
cd EpiCENSUS
```

### 2. Create an isolated environment

Use Python 3.10 or 3.11. The exact environment notes are in `ENV_RECIPE.md`.

```bash
conda create -n epicensus python=3.10 -y
conda activate epicensus
python -m pip install --upgrade pip
pip install numpy pandas scipy scikit-learn matplotlib seaborn tqdm pyyaml biopython
```

Install PyTorch according to the target CUDA version, then install the protein-language-model packages required by the selected tower. Do not silently substitute a different checkpoint: record the checkpoint name, revision, tokenizer, pooling rule, and device in the run log.

### 3. Acquire data and checkpoints

The large files are intentionally not copied into GitHub. Use the source-specific instructions in `data_manifest/` and the provenance files in `MATERIALS_INDEX.md` and `ENV_RECIPE.md`.

For every downloaded file:

1. Record the source URL or accession.
2. Record the download date.
3. Compute SHA256.
4. Compare it with the expected value when one is provided.
5. Store it in the local path expected by the scripts.
6. Keep raw inputs read-only.

Example checksum command:

```bash
python - <<'PY'
from pathlib import Path
import hashlib, sys
p = Path(sys.argv[1])
h = hashlib.sha256()
with p.open('rb') as f:
    for block in iter(lambda: f.read(1024 * 1024), b''):
        h.update(block)
print(h.hexdigest(), p)
PY path/to/file
```

Do not upload raw cohort files, participant-level labels, embeddings, or third-party weights unless their original license explicitly permits redistribution.

### 4. Reconstruct the feature layers

The reported feature stack has three complementary components:

1. Six frozen protein-language-model towers: ProtT5-XL, ESM2-650M, ESM2-150M, ESM2-35M, Ankh, and ESM2-3B.
2. A 27-dimensional invariant physicochemical block selected from candidate features using unlabeled distribution-shift screening.
3. A 580-dimensional Dolphyn-style handcrafted feature block.

For each tower:

- tokenize the amino-acid sequence with the matching tokenizer;
- run the frozen checkpoint;
- mean-pool token representations using the documented masking rule;
- apply the same normalization fitted within the training fold;
- never fit normalization on the held-out target split.

The code must preserve tower order and feature names. A changed order is a new experiment and must not be reported as the frozen result.

### 5. Reproduce the split protocol

Use grouped five-fold cross-validation for internal evaluation. Grouping must prevent related peptides or segment-derived variants from crossing train and validation partitions.

For external transfer:

- keep the encoder stack frozen;
- perform the documented shrink-perturb transfer step;
- use 20% of the target cohort for calibration;
- reserve 80% for final held-out evaluation;
- use the same preprocessing and score direction across cohorts;
- repeat the external evaluation across the specified seeds;
- report the seed-level distribution, not only the best seed.

Any row-wise split, transductive fitting, or calibration on the held-out 80% invalidates comparison with the reported numbers.

### 6. Train and evaluate the fusion model

The downstream fusion head is:

```text
feature concatenation
→ Linear(256) → ReLU → Dropout(0.35)
→ Linear(128) → ReLU → Dropout(0.175)
→ Linear(64) → ReLU
→ binary and continuous prediction heads
```

The evaluated objective combines the binary endpoint, continuous prevalence target, and the documented pairwise-ranking variant. The final hybrid score is:

```text
0.70 × neural prediction
+ 0.15 × HGB prediction
+ 0.15 × Dolphyn-RF prediction
```

Run the scripts in `code/` according to `REBUILD_SPEC.md`. Preserve the random seeds, fold assignments, target transformation, missing-value policy, and metric implementation.

### 7. Reproduce baselines

The baseline comparison must use the same training/evaluation partition and target definition as EpiCENSUS. The repository contains the baseline source and configuration needed for:

- random forest;
- histogram gradient boosting;
- support-vector machine;
- multilayer perceptron;
- logistic regression;
- k-nearest neighbours;
- ridge regression;
- Gaussian naive Bayes;
- Dolphyn-RF;
- MHCFlurry-2.0 where the required model and allele configuration are available;
- BepiPred-3.0 where its original model package is legally available.

Do not compare a model trained on a different label definition or split and call it a matched baseline.

### 8. Reproduce interpretation and landscape checks

The interpretation pipeline uses attribution analysis on held-out predictions. Recompute attributions only after the model and preprocessing are frozen. The within-segment DMS check must keep variants from the same segment together during the appropriate split and must distinguish the oracle-like within-segment result from the grouped-trained global model.

The following checks are required:

- residue-removal sensitivity;
- public-epitope overlap analysis;
- attribution stability across evaluation contexts;
- calibration movement under target transfer;
- within-segment versus grouped-global landscape performance;
- permutation or label-shuffle controls where specified by the corresponding script.

### 9. Validate outputs

At minimum, validate:

```bash
python -m compileall code
python code/<relevant_validation_script>.py
```

Then check:

- every output records the dataset, split, seed, checkpoint, and software version;
- all metric denominators are recoverable;
- no held-out labels enter preprocessing, feature selection, normalization, calibration, or model selection;
- confidence intervals and seed-level summaries use the stated resampling unit;
- generated tables agree with the result JSON files;
- no result is copied manually from a stale run.

### 10. Regenerate figures and manuscript inputs locally

The public repository does not ship the manuscript source. Regenerated figures and tables should be written to a separate local output directory. Compare them to the machine-readable result summaries before using them in any manuscript.

## Data and model licensing

The repository includes provenance and hashes for excluded files, not unauthorized redistributions. Users are responsible for obtaining each dataset and checkpoint under its original terms. In particular:

- cohort-derived or participant-level files may have access restrictions;
- protein-language-model checkpoints may have separate model licenses;
- BepiPred, MHCFlurry, EpiDope, and Dolphyn components retain their original licenses;
- third-party archives in the local research workspace are not automatically redistributable.

## Reproducibility guardrails

- Never use the held-out target labels during feature selection or normalization.
- Never replace grouped splits with random row-wise splits.
- Never report a best-seed value as the primary result without the seed distribution.
- Never mix logits and probabilities when computing prevalence metrics.
- Never silently change the model checkpoint or tokenizer.
- Never commit secrets, access tokens, private raw data, or unlicensed model weights.

## Citation and contact

Please cite the EpiCENSUS manuscript when using this repository. For questions about access-controlled data or checkpoint licensing, contact the corresponding authors rather than redistributing restricted files.
