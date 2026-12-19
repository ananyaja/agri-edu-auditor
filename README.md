
# agri-edu-auditor

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-MobileNetV2-ee4c2c.svg)](https://pytorch.org/)
[![SQL](https://img.shields.io/badge/SQL-BigQuery%20Standard-4285F4.svg)](https://cloud.google.com/bigquery)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Educational repo pairing deterministic CSV data contracts (no silent drops) with a Tomato & Potato leaf-disease classifier.

`agri-edu-auditor` is an open-source, educational repository demonstrating two practical engineering habits for agricultural data and machine learning:
1. **`data_contract/`** — Deterministic CSV auditing and supply/demand reconciliation with **no silent row drops**.
2. **`leaf_edu_ml/`** — An educational 2-crop (Tomato & Potato, 13 classes in the Colab subset) leaf-disease classifier built with transfer learning, outputting top-2 predictions with confidence scores and plain-language remedy cards.

No ads, no marketplace backend, and no hidden filtering—just reproducible fundamentals.

---

## Repository Structure

```text
agri-edu-auditor/
├── README.md
├── LICENSE
├── data_contract/
│   ├── supply.csv
│   ├── demand.csv
│   ├── build_quarantine_log.py
│   └── reconcile.sql              # BigQuery SQL (free-tier friendly)
└── leaf_edu_ml/
    ├── agri_edu_auditor.ipynb     # Train once on free Colab T4 GPU
    ├── remedy_cards.json          # Educational care & extension-officer guidance
    └── infer_cpu.py               # Local/CPU-only inference test
```

## Module 1: `data_contract/` (No Silent Row Drops)

Most quick cleaning scripts silently discard malformed dates, blank keys, or zero/negative quantities. This module enforces a strict accounting contract:

```
Input Rows = Clean Rows + Quarantined Rows
```

- **Local check:** Run `python3 data_contract/build_quarantine_log.py` on `supply.csv` and `demand.csv` to separate valid records from rejected ones, writing every flagged row and its `quarantine_reason` to `quarantine_log.csv`.
- **Cloud SQL practice:** Stage raw extracts in Google Cloud Storage and run `reconcile.sql` in BigQuery to practice validation and dry-run scan checks within free-tier limits.

## Module 2: `leaf_edu_ml/` (Educational Leaf Classifier)

A lightweight **MobileNetV2** transfer-learning prototype trained on a **2-crop subset (Tomato & Potato — 13 classes)** from the open-source PlantVillage dataset.

- **Training:** Run the notebook on a free Google Colab T4 GPU (or Kaggle GPU) rather than paid cloud GPU VMs.
- **Inference:** Export the trained weights (`mobilenetv2_tomato_potato.pt`) and run `infer_cpu.py` on CPU to inspect the **top-2 predictions**, confidence percentages, and corresponding note from `remedy_cards.json`.

## Key Takeaways

- **Accounting beats silent cleaning:** Logging rejected rows with explicit reasons keeps ingestion auditable and prevents hidden data loss.
- **Keep raw staging as strings:** Defer type casting and date parsing until validation rules can catch malformed inputs.
- **Separate GPU training from CPU delivery:** Train once on a free Colab T4 session, then verify lightweight CPU inference locally.
- **Git stays out of Cloud Console:** Use GitHub + `git` for version control, and reserve Google Cloud Console for storage, IAM, and BigQuery SQL.

## Honest Caveats & Limitations

- **Lab vs. field photos:** PlantVillage images are shot on plain, controlled backgrounds. Validation accuracy on that split looks artificially high; real outdoor photos with soil, shadows, and mixed lighting will typically be much noisier.
- **Not a diagnostic tool:** Model outputs are strictly for **educational reference**. Low-confidence predictions should be retaken in bright natural light and verified with a local agricultural extension officer before applying treatments.
- **Cloud free-tier boundary:** Google Cloud's always-free tier does not include free T4 GPUs. Keep GPU training on free Colab/Kaggle sessions and reserve Cloud Console for storage, IAM, and BigQuery SQL practice.

## Reproducing Locally

```shell
git clone https://github.com/ananyaja/agri-edu-auditor.git
cd agri-edu-auditor
python3 data_contract/build_quarantine_log.py
```

### Local Gradio Demo

![Gradio leaf classifier demo](docs/gradio_demo.png)

*Example CPU inference output on a `Potato___Early_blight` sample leaf showing top-2 predictions and the corresponding remedy card.*

## Credits

- **Dataset:** PlantVillage subset via Hugging Face (`GVjahnavi/PlantVillage_dataset`).
- **Backbone:** `MobileNetV2` transfer learning via PyTorch / `torchvision`.
- **Author:** Maintained by Ananyaja Debadipta (`ananyaja`).

## License

Licensed under the **MIT License**. See [`LICENSE`](LICENSE) for full terms.


