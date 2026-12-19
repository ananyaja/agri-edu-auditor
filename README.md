
# agri-edu-auditor

A small, learning-first repository combining two verifiable engineering modules:
1. **`data_contract/`** — Deterministic CSV auditing and supply/demand reconciliation with **no silent row drops**.
2. **`leaf_edu_ml/`** — An educational 2-crop (Tomato & Potato) leaf-disease classifier built with transfer learning, outputting top-2 predictions with confidence scores and plain-language remedy cards.

No ads, no marketplace backend, and no hidden filtering—just reproducible fundamentals.

---

## Repository Structure

```text
agri-edu-auditor/
├── README.md
├── data_contract/
│   ├── supply.csv
│   ├── demand.csv
│   ├── build_quarantine_log.py
│   └── reconcile.sql          # BigQuery SQL (partitioned/clustered, free-tier friendly)
└── leaf_edu_ml/
    ├── train_mobilenetv2.ipynb # Train once on free Colab T4 GPU
    ├── remedy_cards.json       # Educational care & extension-officer guidance
    └── infer_cpu.py            # Local/CPU-only inference test
```

## Module 1: `data_contract/` (No Silent Row Drops)

Most quick cleaning scripts silently discard malformed dates, blank keys, or zero/negative quantities. This module enforces a strict accounting contract:

```
Input Rows = Clean Rows + Quarantined Rows
```

- **Local check:** Run `build_quarantine_log.py` on `supply.csv` and `demand.csv` to separate valid records from rejected ones, writing every flagged row and its `quarantine_reason` to `quarantine_log.csv`.
- **Cloud SQL practice:** Stage raw extracts in Google Cloud Storage and run `reconcile.sql` in BigQuery to practice partitioned/clustered tables and dry-run scan checks within free-tier limits.

## Module 2: `leaf_edu_ml/` (Educational Leaf Classifier)

A lightweight **MobileNetV2** transfer-learning prototype trained on a balanced **2-crop subset (Tomato & Potato)** from the open-source PlantVillage dataset.

- **Training:** Run `train_mobilenetv2.ipynb` on a free Google Colab T4 GPU (or Kaggle GPU) rather than paid cloud GPU VMs.
- **Inference:** Export the trained weights and run `infer_cpu.py` on CPU to inspect the **top-2 predictions**, confidence percentages, and corresponding note from `remedy_cards.json`.

## Honest Caveats & Limitations

- **Lab vs. field photos:** PlantVillage images are shot on plain, controlled backgrounds. Validation accuracy on that split looks artificially high; real outdoor photos with soil, shadows, and mixed lighting will typically be much noisier.
- **Not a diagnostic tool:** Model outputs are strictly for **educational reference**. Low-confidence predictions should be retaken in bright natural light and verified with a local agricultural extension officer before applying treatments.
- **Cloud free-tier boundary:** Google Cloud's always-free tier does not include free T4 GPUs. Keep GPU training on free Colab/Kaggle sessions and reserve Cloud Console for storage, IAM, and BigQuery SQL practice.

## Reproducing Locally

```shell
git clone [https://github.com/ananyaja/agri-edu-auditor.git](https://github.com/ananyaja/agri-edu-auditor.git)
cd agri-edu-auditor
```

*(Instructions for running each module live inside their respective folders.)*
