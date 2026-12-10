"""Check preserved files and recorded result totals without executing model code."""

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def load_csv(name):
    with (ROOT / name).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    provenance = json.loads((ROOT / "PROVENANCE.json").read_text())
    for artifact in provenance["preserved_artifacts"]:
        digest = hashlib.sha256((ROOT / artifact["file"]).read_bytes()).hexdigest()
        require(digest == artifact["sha256"], f"Changed artifact: {artifact['file']}")

    combined = load_csv("results/model_responses.csv")
    evaluated = load_csv("results/evaluation_results.csv")
    summary = load_csv("results/model_summary.csv")
    require(len(combined) == len(evaluated) == 120, "Expected 120 retained responses.")
    key = lambda row: (row["model"], row["prompt_id"])
    before = {key(row): row for row in combined}
    after = {key(row): row for row in evaluated}
    require(len(before) == len(after) == 120 and before.keys() == after.keys(), "Duplicate or mismatched response identifiers.")
    for identifier, original in before.items():
        for field, value in original.items():
            if field != "correctness":
                require(after[identifier][field] == value, f"Changed response field: {identifier}, {field}")

    models = sorted({row["model"] for row in evaluated})
    require(len(models) == 20 and len(summary) == 20, "Expected twenty models.")
    require(len({row["model"] for row in summary}) == 20, "Duplicate summary model.")
    summaries = {row["model"]: row for row in summary}
    require(set(summaries) == set(models), "Summary models differ from the response files.")
    statuses = Counter(row["evaluation_status"] for row in evaluated)
    require(statuses == {"PASS": 72, "FAIL": 7, "ERROR": 41}, "Response classifications differ from the recorded results.")
    passed = sum(int(row["tests_passed"]) for row in evaluated)
    total = sum(int(row["tests_total"]) for row in evaluated)
    require((passed, total) == (267, 420), "Unexpected test-case totals.")
    for model in models:
        rows = [row for row in evaluated if row["model"] == model]
        require({row["prompt_id"] for row in rows} == {f"Q{i}" for i in range(1, 7)}, f"Incomplete task set: {model}")
        record = summaries[model]
        passed_cases = sum(int(row["tests_passed"]) for row in rows)
        total_cases = sum(int(row["tests_total"]) for row in rows)
        require(total_cases == 21, f"Unexpected test denominator: {model}")
        require(int(record["tests_passed"]) == passed_cases and int(record["tests_total"]) == total_cases, f"Summary test counts disagree: {model}")
        require(abs(float(record["test_case_accuracy_percent"]) - round(100 * passed_cases / total_cases, 2)) < 0.00001, f"Summary accuracy disagrees: {model}")
        for status, column in [("PASS", "pass_count"), ("FAIL", "fail_count"), ("ERROR", "error_count")]:
            require(int(record[column]) == sum(row["evaluation_status"] == status for row in rows), f"Summary status count disagrees: {model}")
        for row in rows:
            p, n = int(row["tests_passed"]), int(row["tests_total"])
            require(0 <= p <= n, f"Invalid test count: {key(row)}")
            require(row["correctness"] == ("1" if row["evaluation_status"] == "PASS" else "0"), f"Correctness flag disagrees: {key(row)}")
            require(abs(float(row["test_pass_percentage"]) - round(100 * p / n, 2)) < 0.00001, f"Test percentage disagrees: {key(row)}")
            if row["evaluation_status"] == "PASS":
                require(p == n, f"PASS has failed cases: {key(row)}")
            elif row["evaluation_status"] == "ERROR":
                require(p == 0, f"ERROR has credited cases: {key(row)}")

    print("Preserved artifact checksums: verified")
    print("Response contents and model summaries: consistent")
    print("20 models; 6 tasks each; 120 retained responses")
    print("PASS 72; FAIL 7; ERROR 41")
    print(f"Test-case accuracy: {passed}/{total} = {100 * passed / total:.2f}%")
    print("No generated Python responses were executed.")


if __name__ == "__main__":
    main()
