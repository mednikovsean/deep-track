import csv
import re
from collections import defaultdict
from pathlib import Path

RESULTS_FILE = Path("results/claude-haiku-5-5_v1_run1.csv")
GOLD_FILE = Path("gold.csv")
ALLOWED = {"gym", "bedroom", "office", "kitchen", "beach"}

MODEL_PRICES = {}
MODEL_PRICES["claude-haiku-5-5"] = {"price_in": 0.1, "price_out": 0.5 }
MODEL_PRICES["claude-sonnet-5-5"] = {"price_in": 2.0, "price_out": 10.0 }


def score_image(path, gold, results):
    label = gold[path]["label"]
    slice_name = gold[path]["slice"]

    if path not in results:
        return {
            "label": label,
            "slice": slice_name,
            "missing": True,
            "correct": False,
            "strict_ok": False,
            "raw": "",
            "normalized": "",
        }

    raw = results[path]["prediction"]
    normalized = re.sub(r"[^a-z]", "", raw.lower())

    return {
        "label": label,
        "slice": slice_name,
        "missing": False,
        "correct": normalized == label,
        "strict_ok": raw in ALLOWED,
        "raw": raw,
        "normalized": normalized,
    }


def score_file(results_file, verbose=True):
    if verbose: print(f"\n=== {results_file.name} ===")

    model = results_file.stem.split("_")[0]

    if model not in MODEL_PRICES:
        raise ValueError(f"No prices for model {model!r}. Add it to MODEL_PRICES.")

    price_in = MODEL_PRICES[model]["price_in"]
    price_out = MODEL_PRICES[model]["price_out"]

    gold = {}
    results = {}
    scores = []
    total_in_tokens = 0
    total_out_tokens = 0
    seconds = []

    strict_count = 0
    normalized_count = 0
    format_violation_count = 0
    missing_count = 0

    label_groups = defaultdict(list)
    slice_groups = defaultdict(list)
    correct_by_image = {}

    with GOLD_FILE.open("r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            image_path = row["image_path"]
            gold[image_path] = {"label": row["label"], "slice": row["slice"]}

    with results_file.open("r", newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            image_path = row["image_path"]
            results[image_path] = row
            total_in_tokens += int(row["input_tokens"])
            total_out_tokens += int(row["output_tokens"])
            seconds.append(float(row["seconds"]))

    for ip in gold:
        score = score_image(ip, gold, results)
        correct = score["correct"]
        strict_ok = score["strict_ok"]
        missing = score["missing"]
        label = score["label"]
        slice_name = score["slice"]
        prediction = score["raw"]

        label_groups[label].append(score)
        slice_groups[slice_name].append(score)
        correct_by_image[ip] = score["correct"]

        if correct and strict_ok:
            strict_count += 1
        if correct:
            normalized_count += 1

        if missing:
            missing_count += 1
            if verbose:
                print(f"MISSING  {ip}  expected: {label}")
        elif not correct:
            if verbose:
                print(f"WRONG  {ip}  expected: {label}  got: {prediction}")
        elif not strict_ok:
            format_violation_count += 1
            if verbose:
                print(f"FORMAT  {ip}  expected: {label}  got: {prediction!r}")

        scores.append(score)

    total = len(scores)
    strict = strict_count / total if total else 0.0
    normalized = normalized_count / total if total else 0.0
    if verbose:
        print(f"Strict:      {strict_count}/{total} ({strict:.1%})")
        print(f"Normalized:  {normalized_count}/{total} ({normalized:.1%})")
        print(f"Format violations: {format_violation_count}   Missing: {missing_count}")

    for heading, groups in (("By label", label_groups), ("By slice", slice_groups)):
        parts = []
        for name, group in sorted(groups.items()):
            right = sum(1 for s in group if s["correct"])
            parts.append(f"{name} {right}/{len(group)}")
        if verbose: print(f"{heading}:  {', '.join(parts)}")

    cost = (
        (total_in_tokens / 1_000_000) * price_in
        + (total_out_tokens / 1_000_000) * price_out
    )
    cost_per_1k = (cost / total) * 1_000 if total else 0.0
    average_time_elapsed = sum(seconds) / len(seconds) if seconds else None

    if verbose: print(f"Cost: ${cost:.6f}   Per 1,000: ${cost_per_1k:.4f}")
    if seconds:
        slowest_time_elapsed = max(seconds)
        if verbose: print(
            f"Avg latency: {average_time_elapsed:.2f}s   "
            f"Slowest: {slowest_time_elapsed:.2f}s"
        )
    else:
        if verbose: print("Latency: n/a")

    return {
        "file": results_file.name,
        "strict": strict,
        "normalized": normalized,
        "format_violations": format_violation_count,
        "missing": missing_count,
        "cost_per_1k": cost_per_1k,
        "avg_latency": average_time_elapsed,
        "correct_by_image": correct_by_image,
        "avg_out_tokens": total_out_tokens / len(results) if results else 0.0,
    }


if __name__ == "__main__":
    score_file(RESULTS_FILE)