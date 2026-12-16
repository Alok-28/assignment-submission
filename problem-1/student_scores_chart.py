"""
Task 2 - Data processing and visualisation.

Fetches students' test scores from an API, calculates the average score
and draws a bar chart (one bar per student, a dashed line for the average,
bars below the average highlighted).

Expected API response: a JSON list (or {"students": [...]}) of
  {"name": "...", "score": 87}     # "subject" is optional

Usage:
  python mock_api.py &                                   # or point --url at a real API
  python student_scores_chart.py --url http://127.0.0.1:8000/students
  python student_scores_chart.py --file scores.json      # offline alternative
"""
import argparse
import json
import statistics
import sys

import matplotlib

matplotlib.use("Agg")  # render to file; works on servers without a display
import matplotlib.pyplot as plt
import requests


def load_scores(url: str | None, file: str | None) -> list[dict]:
    if file:
        with open(file, encoding="utf-8") as f:
            payload = json.load(f)
    else:
        resp = requests.get(url, timeout=15)
        resp.raise_for_status()
        payload = resp.json()

    records = payload.get("students", []) if isinstance(payload, dict) else payload
    clean = []
    for r in records:
        try:
            clean.append({"name": str(r["name"]), "score": float(r["score"])})
        except (KeyError, TypeError, ValueError):
            print(f"Skipping malformed record: {r}", file=sys.stderr)
    if not clean:
        sys.exit("No valid score records found.")
    return clean


def summarise(students: list[dict]) -> dict:
    scores = [s["score"] for s in students]
    return {
        "count": len(scores),
        "average": statistics.mean(scores),
        "median": statistics.median(scores),
        "highest": max(students, key=lambda s: s["score"]),
        "lowest": min(students, key=lambda s: s["score"]),
    }


def plot(students: list[dict], avg: float, out: str) -> None:
    students = sorted(students, key=lambda s: s["score"], reverse=True)
    names = [s["name"] for s in students]
    scores = [s["score"] for s in students]
    colors = ["#2a78d6" if sc >= avg else "#e8a33d" for sc in scores]

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(names, scores, color=colors)
    ax.axhline(avg, color="#444", linestyle="--", linewidth=1.2)
    ax.text(len(names) - 0.5, avg + 1, f"Average {avg:.1f}", ha="right", va="bottom", fontsize=10)
    ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=9)

    ax.set_title("Student test scores", fontsize=14, loc="left")
    ax.set_ylabel("Score")
    ax.set_ylim(0, max(100, max(scores) + 10))
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    fig.savefig(out, dpi=150)
    print(f"Chart saved to {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="API endpoint returning student scores")
    src.add_argument("--file", help="local JSON file with the same shape")
    ap.add_argument("--out", default="scores_chart.png")
    args = ap.parse_args()

    try:
        students = load_scores(args.url, args.file)
    except requests.RequestException as e:
        sys.exit(f"API request failed: {e}")

    s = summarise(students)
    print(f"Students : {s['count']}")
    print(f"Average  : {s['average']:.2f}")
    print(f"Median   : {s['median']:.2f}")
    print(f"Highest  : {s['highest']['name']} ({s['highest']['score']:.0f})")
    print(f"Lowest   : {s['lowest']['name']} ({s['lowest']['score']:.0f})")
    plot(students, s["average"], args.out)


if __name__ == "__main__":
    main()
