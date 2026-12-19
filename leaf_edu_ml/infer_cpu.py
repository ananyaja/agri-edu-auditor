#!/usr/bin/env python3
"""CPU-only inference helper outputting top-2 predictions and remedy guidance."""

import argparse
import json
from pathlib import Path

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms

DEFAULT_CLASSES = [
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

TRANSFORM = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


def get_remedy(class_name: str, cards: dict) -> dict:
    for key in ("healthy", "Early_blight", "Late_blight"):
        if key.lower() in class_name.lower():
            return cards[key]
    return cards["default"]


def load_model(weights_path: Path, num_classes: int) -> nn.Module:
    model = models.mobilenet_v2(weights=None)
    model.classifier[1] = nn.Linear(model.last_channel, num_classes)
    state = torch.load(weights_path, map_location="cpu")
    model.load_state_dict(state)
    model.eval()
    return model


def main() -> None:
    parser = argparse.ArgumentParser(description="Educational leaf-disease CPU inference")
    parser.add_argument("--image", required=True, type=Path, help="Path to leaf image")
    parser.add_argument("--weights", required=True, type=Path, help="Path to .pt state_dict")
    parser.add_argument(
        "--cards",
        default=Path(__file__).resolve().parent / "remedy_cards.json",
        type=Path,
        help="Path to remedy_cards.json",
    )
    parser.add_argument("--threshold", default=0.65, type=float, help="Low-confidence threshold")
    args = parser.parse_args()

    cards = json.loads(args.cards.read_text(encoding="utf-8"))
    model = load_model(args.weights, num_classes=len(DEFAULT_CLASSES))

    img = Image.open(args.image).convert("RGB")
    x = TRANSFORM(img).unsqueeze(0)

    with torch.no_grad():
        probs = torch.softmax(model(x), dim=1)[0]
        top_probs, top_idxs = torch.topk(probs, k=2)

    top1_cls, top1_conf = DEFAULT_CLASSES[top_idxs[0].item()], top_probs[0].item()
    top2_cls, top2_conf = DEFAULT_CLASSES[top_idxs[1].item()], top_probs[1].item()

    print("=== EDUCATIONAL PREDICTION (NOT A FINAL DIAGNOSIS) ===")
    print(f"1. {top1_cls}: {top1_conf:.1%}")
    print(f"2. {top2_cls}: {top2_conf:.1%}")

    if top1_conf < args.threshold:
        print("\n[!] Low confidence: retake in bright natural light or consult a local officer.")

    card = get_remedy(top1_cls, cards)
    print(f"\nRemedy Card — {top1_cls}")
    print(f"Note: {card['summary']}")
    for step in card["actions"]:
        print(f"  - {step}")


if __name__ == "__main__":
    main()
