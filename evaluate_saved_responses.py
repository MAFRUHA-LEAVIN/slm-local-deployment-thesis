"""Run the preserved evaluator with explicit input and output paths.

This packaging helper does not change the original tests or scoring procedure.
It executes generated Python code and must be run in an isolated environment.
"""

import argparse
import csv
import runpy
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=root / "university_120_combined.csv")
    parser.add_argument("--output", type=Path, default=root / "derived/university_120_reevaluated.csv")
    args = parser.parse_args()
    source = args.input.resolve()
    destination = args.output.resolve()
    if not source.is_file():
        parser.error(f"Input file does not exist: {source}")
    if destination.exists():
        parser.error(f"Output already exists; choose a new path: {destination}")

    evaluator = runpy.run_path(str(root / "evaluate_correctness_university.py"))
    with source.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if not {"model", "prompt_id", "response"}.issubset(reader.fieldnames or []):
            parser.error("Input needs model, prompt_id and response columns.")
        rows = list(reader)
    if not rows:
        parser.error("Input contains no responses.")
    unknown = {row["prompt_id"] for row in rows} - set(evaluator["TESTS"])
    if unknown:
        parser.error(f"Unknown prompt identifiers: {sorted(unknown)}")

    destination.parent.mkdir(parents=True, exist_ok=True)
    evaluate = evaluator["main"]
    evaluate.__globals__["INPUT_FILE"] = source
    evaluate.__globals__["OUTPUT_FILE"] = destination
    evaluate()


if __name__ == "__main__":
    main()
