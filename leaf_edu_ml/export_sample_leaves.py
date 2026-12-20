from collections import defaultdict
from pathlib import Path
import random
import re
from datasets import load_dataset

def _slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")

if not all(k in globals() for k in ("val_indices", "ds", "label_names")):
    ds = load_dataset("GVjahnavi/PlantVillage_dataset", split="train")
    label_names = ds.features["label"].names
    target_indices = [
        i for i, name in enumerate(label_names)
        if name.startswith("Tomato") or name.startswith("Potato")
    ]
    idx_to_new = {old_idx: new_idx for new_idx, old_idx in enumerate(target_indices)}

    rng = random.Random(42)
    buckets = defaultdict(list)
    for row_idx, lbl in enumerate(ds["label"]):  # faster than iterating full rows
        if lbl in idx_to_new:
            buckets[lbl].append(row_idx)

    val_indices = []
    for lbl in sorted(buckets):
        idxs = list(buckets[lbl])
        rng.shuffle(idxs)
        picked = idxs[:120]
        split = int(0.8 * len(picked))
        val_indices.extend(picked[split:])

out_dir = Path("/content/sample_leaves")
out_dir.mkdir(parents=True, exist_ok=True)

for idx in val_indices[:5]:
    row = ds[int(idx)]
    cls_name = _slug(label_names[row["label"]])
    img_path = out_dir / f"{idx}_{cls_name}.jpg"
    row["image"].convert("RGB").save(img_path, quality=95)
    print("Saved:", img_path)
