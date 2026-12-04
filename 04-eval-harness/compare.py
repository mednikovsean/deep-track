from score import score_file
from pathlib import Path

files = sorted(Path("results").glob("*.csv"))

scores = []

for f in files:
    scores.append(score_file(f, verbose=False))

print(f"{'run':<38}{'strict':>8}{'norm':>8}{'format':>8}{'$/1k':>9}{'avg s':>8}{'out tok':>8}")
for s in scores:
   run = Path(s["file"]).stem
   cost = f"${s['cost_per_1k']:.4f}"
   latency = f"{s['avg_latency']:.2f}" if s["avg_latency"] is not None else "n/a"
   print(
        f"{run:<38}{s['strict']:>8.1%}{s['normalized']:>8.1%}"
        f"{s['format_violations']:>8}{cost:>9}{latency:>8}{s['avg_out_tokens']:>8.1f}"
    )

haiku_v1 = [
    s for s in scores
    if s["file"].split("_")[:2] == ["claude-haiku-5-5", "v1"]
]

print("\nHaiku v1 consistency")

if haiku_v1:
    total_runs = len(haiku_v1)

    for image in haiku_v1[0]["correct_by_image"]:
        correct_runs = sum(run["correct_by_image"][image] for run in haiku_v1)

        if correct_runs < total_runs:
            print(f"{image}: correct in {correct_runs} of {total_runs} runs")