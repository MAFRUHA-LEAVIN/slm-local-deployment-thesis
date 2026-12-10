import csv
from collections import defaultdict
from statistics import mean

INPUT = "final-results/university_120_evaluated.csv"
OUTPUT = "final-results/university_20_model_summary.csv"

with open(INPUT, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

by_model = defaultdict(list)

for row in rows:
    by_model[row["model"]].append(row)


def avg(rows, field):
    values = [
        float(r[field])
        for r in rows
        if r[field] not in ("", None)
    ]

    return round(mean(values), 3) if values else ""


summary = []

for model in sorted(by_model):
    model_rows = by_model[model]

    tasks_passed = sum(
        int(r["correctness"])
        for r in model_rows
    )

    tasks_total = len(model_rows)

    tests_passed = sum(
        int(r["tests_passed"])
        for r in model_rows
    )

    tests_total = sum(
        int(r["tests_total"])
        for r in model_rows
    )

    pass_count = sum(
        r["evaluation_status"] == "PASS"
        for r in model_rows
    )

    fail_count = sum(
        r["evaluation_status"] == "FAIL"
        for r in model_rows
    )

    error_count = sum(
        r["evaluation_status"] == "ERROR"
        for r in model_rows
    )

    summary.append(
        {
            "model": model,
            "inference_method": model_rows[0][
                "inference_method"
            ],
            "tasks_passed": tasks_passed,
            "tasks_total": tasks_total,
            "task_accuracy_percent": round(
                tasks_passed / tasks_total * 100,
                2,
            ),
            "tests_passed": tests_passed,
            "tests_total": tests_total,
            "test_case_accuracy_percent": round(
                tests_passed / tests_total * 100,
                2,
            ),
            "pass_count": pass_count,
            "fail_count": fail_count,
            "error_count": error_count,
            "avg_total_time_sec": avg(
                model_rows,
                "total_duration_sec",
            ),
            "avg_load_time_sec": avg(
                model_rows,
                "load_duration_sec",
            ),
            "avg_generation_time_sec": avg(
                model_rows,
                "generation_duration_sec",
            ),
            "avg_generation_tokens_per_sec": avg(
                model_rows,
                "generation_tokens_per_sec",
            ),
            "avg_generated_tokens": avg(
                model_rows,
                "generated_tokens",
            ),
        }
    )


fieldnames = [
    "model",
    "inference_method",
    "tasks_passed",
    "tasks_total",
    "task_accuracy_percent",
    "tests_passed",
    "tests_total",
    "test_case_accuracy_percent",
    "pass_count",
    "fail_count",
    "error_count",
    "avg_total_time_sec",
    "avg_load_time_sec",
    "avg_generation_time_sec",
    "avg_generation_tokens_per_sec",
    "avg_generated_tokens",
]


with open(
    OUTPUT,
    "w",
    newline="",
    encoding="utf-8",
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=fieldnames,
    )

    writer.writeheader()
    writer.writerows(summary)


print("Created:", OUTPUT)
print("Models:", len(summary))

for row in summary:
    print(
        f"{row['model']} -> "
        f"{row['tests_passed']}/"
        f"{row['tests_total']} "
        f"({row['test_case_accuracy_percent']}%)"
    )
