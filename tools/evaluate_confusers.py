#!/usr/bin/env python3
"""Evaluate YAMNet false positives on speech, music, household, and silence clips.

The audio is not committed. Expected layout:

  .dev-tools/downloads/esc50-confusers/*.wav   (ESC-50, CC BY-NC 3.0)
  .dev-tools/downloads/confusers/*.wav         (generated speech/music/silence)
  .dev-tools/downloads/confusers/categories.json

Each clip is resampled to 16 kHz mono PCM16 and reduced to the highest-RMS
2-second window, matching the backend's production window rule.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import wave
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "backend"))

from app.classifier import YamnetClassifier  # noqa: E402

MODEL_HANDLE = "https://tfhub.dev/google/yamnet/1"
CLASS_MAP_URL = (
    "https://raw.githubusercontent.com/tensorflow/models/master/"
    "research/audioset/yamnet/yamnet_class_map.csv"
)
THRESHOLDS = (0.05, 0.35)


def load_pcm16_window(path: Path) -> bytes:
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        width = wav.getsampwidth()
        rate = wav.getframerate()
        raw = wav.readframes(wav.getnframes())

    if width != 2:
        raise ValueError(f"{path.name}: expected 16-bit PCM, got {width * 8}-bit")
    samples = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        samples = samples.reshape(-1, channels).mean(axis=1)

    if rate != 16000:
        target_len = int(round(len(samples) * 16000 / rate))
        source_x = np.arange(len(samples), dtype=np.float64)
        target_x = np.arange(target_len, dtype=np.float64) * rate / 16000.0
        samples = np.interp(target_x, source_x, samples).astype(np.float32)

    window = 32000
    if len(samples) < window:
        samples = np.pad(samples, (0, window - len(samples)))
    elif len(samples) > window:
        best_start = 0
        best_power = -1.0
        for start in range(0, len(samples) - window + 1, 1600):
            power = float(np.mean(samples[start:start + window] ** 2))
            if power > best_power:
                best_power = power
                best_start = start
        samples = samples[best_start:best_start + window]

    pcm = np.clip(samples * 32767.0, -32768, 32767).astype("<i2")
    return pcm.tobytes()


def load_categories(path: Path) -> dict[str, str]:
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    return {str(key): str(value) for key, value in data.items()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--esc50-dir", default=str(PROJECT_ROOT / ".dev-tools/downloads/esc50-confusers"))
    parser.add_argument("--confuser-dir", default=str(PROJECT_ROOT / ".dev-tools/downloads/confusers"))
    parser.add_argument("--categories", default=str(PROJECT_ROOT / ".dev-tools/downloads/confusers/categories.json"))
    parser.add_argument("--json-out", default=str(PROJECT_ROOT / "docs/ml-confusers.json"))
    parser.add_argument("--md-out", default=str(PROJECT_ROOT / "docs/ml-confusers.md"))
    args = parser.parse_args()

    esc50 = Path(args.esc50_dir)
    generated = Path(args.confuser_dir)
    categories = load_categories(Path(args.categories))

    files = sorted([*esc50.glob("*.wav"), *generated.glob("*.wav")])
    if not files:
        print("no WAV files found", file=sys.stderr)
        return 1

    classifier = YamnetClassifier(0.0, MODEL_HANDLE, CLASS_MAP_URL)
    results = []
    for path in files:
        category = categories.get(path.name, "unknown")
        pcm = load_pcm16_window(path)
        scores = {}
        for threshold in THRESHOLDS:
            classifier.threshold = threshold
            result = classifier.predict_pcm16(pcm, 16000)
            scores[str(threshold)] = {
                "crying": result.crying,
                "confidence": result.confidence,
                "streak": result.consecutive_windows,
            }
        results.append({"file": path.name, "category": category, "scores": scores})
        print(
            f"{path.name:35s} {category:14s} "
            f"0.05={scores['0.05']['confidence']:.4f}/{scores['0.05']['crying']} "
            f"0.35={scores['0.35']['confidence']:.4f}/{scores['0.35']['crying']}"
        )

    summary = []
    for threshold in THRESHOLDS:
        key = str(threshold)
        by_category = defaultdict(lambda: {"count": 0, "false_positives": 0, "max_confidence": 0.0})
        for item in results:
            bucket = by_category[item["category"]]
            bucket["count"] += 1
            bucket["false_positives"] += int(item["scores"][key]["crying"])
            bucket["max_confidence"] = max(bucket["max_confidence"], item["scores"][key]["confidence"])
        summary.append({"threshold": threshold, "by_category": dict(sorted(by_category.items()))})

    output = {
        "model": MODEL_HANDLE,
        "window": "16 kHz mono PCM16, highest-RMS 2 s",
        "thresholds": list(THRESHOLDS),
        "files": results,
        "summary": summary,
    }
    json_path = Path(args.json_out)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Common-confuser classifier evaluation",
        "",
        "YAMNet `baby cry, infant cry` adapter, 16 kHz mono PCM16, highest-RMS 2 s window.",
        "False positive means the two-adjacent-frame rule confirmed a cry.",
        "",
    ]
    for entry in summary:
        lines.append(f"## Threshold {entry['threshold']}")
        lines.append("")
        lines.append("| Category | Clips | False positives | Max confidence |")
        lines.append("|---|---:|---:|---:|")
        for category, bucket in entry["by_category"].items():
            lines.append(
                f"| {category} | {bucket['count']} | {bucket['false_positives']} | "
                f"{bucket['max_confidence']:.4f} |"
            )
        lines.append("")
    md_path = Path(args.md_out)
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {json_path} and {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
