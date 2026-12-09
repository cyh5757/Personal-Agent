"""Run a frozen synthetic image-segmentation benchmark with Python alone."""

import hashlib
import json
from collections import Counter
from pathlib import Path
from statistics import mean


def otsu_threshold(pixels: list[int]) -> int:
    counts = Counter(pixels)
    total = len(pixels)
    intensity_sum = sum(pixels)
    left_count = left_sum = 0
    best_score, best_threshold = -1, min(pixels)
    for value, count in sorted(counts.items()):
        left_count += count
        left_sum += value * count
        right_count = total - left_count
        if not right_count:
            break
        numerator = (left_sum * total - intensity_sum * left_count) ** 2
        score = numerator / (left_count * right_count)
        if score > best_score:
            best_score, best_threshold = score, value
    return best_threshold


def dice(pixels: list[int], mask: list[int], threshold: int) -> float:
    positive = [pixel > threshold for pixel in pixels]
    denominator = sum(positive) + sum(mask)
    overlap = sum(prediction and truth for prediction, truth in zip(positive, mask, strict=True))
    return 2 * overlap / denominator if denominator else 1.0


def evaluate(dataset: dict, protocol: dict) -> dict:
    if protocol["metric"] != "macro_dice" or protocol["baseline_calibration"] != "maximize_development_macro_dice":
        raise ValueError("Unsupported evaluation protocol")
    samples = {row["id"]: row for row in dataset["samples"]}
    if len(samples) != len(dataset["samples"]):
        raise ValueError("Duplicate sample ID")
    development, test = protocol["development_ids"], protocol["test_ids"]
    if (not development or not test or len(set(development + test)) != len(development + test)
            or not set(development + test).issubset(samples)):
        raise ValueError("Invalid development/test split")
    dev_groups = {samples[key]["group"] for key in development}
    if any(samples[key]["group"] in dev_groups for key in test):
        raise ValueError("Acquisition-group leakage across development and test")
    for key in development + test:
        pixels, mask = samples[key]["pixels"], samples[key]["mask"]
        if (not pixels or len(pixels) != len(mask) or any(pixel not in range(256) for pixel in pixels)
                or any(code not in (0, 1) for code in mask)):
            raise ValueError(f"Invalid grayscale/mask pair: {key}")
    dev_scores = [
        mean(dice(samples[key]["pixels"], samples[key]["mask"], threshold) for key in development)
        for threshold in range(256)
    ]
    best = max(dev_scores)
    tied = [threshold for threshold, score in enumerate(dev_scores) if score == best]
    fixed_threshold = tied[len(tied) // 2]
    results = []
    for key in test:
        pixels, mask = samples[key]["pixels"], samples[key]["mask"]
        threshold = otsu_threshold(pixels)
        results.append({
            "id": key, "otsu_threshold": threshold,
            "fixed_dice": dice(pixels, mask, fixed_threshold),
            "otsu_dice": dice(pixels, mask, threshold),
        })
    return {
        "metric": "macro_dice", "test_count": len(results), "fixed_threshold": fixed_threshold,
        "fixed_dice": round(mean(row["fixed_dice"] for row in results), 6),
        "otsu_dice": round(mean(row["otsu_dice"] for row in results), 6),
        "samples": results,
    }


def main() -> None:
    folder = Path(__file__).resolve().parent
    checksums = json.loads((folder / "checksums.json").read_text(encoding="utf-8"))
    inputs = {}
    for name in ("dataset.json", "protocol.json", "evaluate.py"):
        content = (folder / name).read_bytes()
        if hashlib.sha256(content).hexdigest() != checksums[name]:
            raise SystemExit(f"Checksum mismatch: {name}")
        if name != "evaluate.py":
            inputs[name] = json.loads(content)
    print(json.dumps(evaluate(inputs["dataset.json"], inputs["protocol.json"]), indent=2))


if __name__ == "__main__":
    main()
