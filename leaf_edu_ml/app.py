#!/usr/bin/env python3
"""Minimal Gradio UI wrapping infer_cpu.py's model loader and remedy cards."""

import json
import os
from pathlib import Path

import gradio as gr
import torch
from PIL import Image

from infer_cpu import DEFAULT_CLASSES, TRANSFORM, get_remedy, load_model

BASE_DIR = Path(__file__).resolve().parent
WEIGHTS_PATH = Path(
    os.environ.get("AGRI_WEIGHTS_PATH", BASE_DIR.parent / "mobilenetv2_tomato_potato.pt")
)
CARDS_PATH = BASE_DIR / "remedy_cards.json"

CARDS = json.loads(CARDS_PATH.read_text(encoding="utf-8"))
MODEL = load_model(WEIGHTS_PATH, num_classes=len(DEFAULT_CLASSES)) if WEIGHTS_PATH.exists() else None


def predict_leaf(image: Image.Image | None, threshold: float = 0.65):
    if image is None:
        return {}, "Upload a Tomato or Potato leaf image to run inference."

    if MODEL is None:
        return (
            {},
            f"Weights file not found at `{WEIGHTS_PATH}`. Export `mobilenetv2_tomato_potato.pt` first or set `AGRI_WEIGHTS_PATH`.",
        )

    img = image.convert("RGB")
    x = TRANSFORM(img).unsqueeze(0)

    with torch.no_grad():
        probs = torch.softmax(MODEL(x), dim=1)[0]
        top_probs, top_idxs = torch.topk(probs, k=2)

    scores = {
        DEFAULT_CLASSES[idx.item()]: float(prob.item())
        for prob, idx in zip(top_probs, top_idxs)
    }

    top1_cls = DEFAULT_CLASSES[top_idxs[0].item()]
    top1_conf = float(top_probs[0].item())
    card = get_remedy(top1_cls, CARDS)

    lines = [
        "### Educational Reference Only (Not a Final Diagnosis)",
        f"- **Top-1:** `{top1_cls}` ({top1_conf:.1%})",
        f"- Summary:",
    ]
    if top1_conf < threshold:
        lines.append(
            f"- **Low confidence (< {threshold:.0%}):** Retake in bright natural light or check with a local agricultural extension officer."
        )
    lines.append("- **Guidance:**")
    for action in card["actions"]:
        lines.append(f"  - {action}")

    return scores, "\n".join(lines)


demo = gr.Interface(
    fn=predict_leaf,
    inputs=[
        gr.Image(type="pil", label="Leaf Image (Tomato / Potato)"),
        gr.Slider(0.1, 0.95, value=0.65, step=0.05, label="Confidence Threshold"),
    ],
    outputs=[
        gr.Label(num_top_classes=2, label="Top-2 Predictions"),
        gr.Markdown(label="Remedy Card"),
    ],
    title="agri-edu-auditor — Leaf Classifier",
    description="CPU-only MobileNetV2 educational demo reusing `load_model` and `remedy_cards.json`.",
)

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", share=True)
