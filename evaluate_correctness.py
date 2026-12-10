import csv
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


INPUT_FILE = Path("final-results/university_84_combined.csv")
OUTPUT_FILE = Path("final-results/university_84_evaluated.csv")


TESTS = {
    "Q1": {
        "function": "largest_number",
        "tests": """
check(largest_number([1, 5, 3, 2]), 5, "basic positive integers")
check(largest_number([-7, -2, -9]), -2, "negative integers")
check(largest_number([42]), 42, "single element")
""",
        "total": 3,
    },

    "Q2": {
        "function": "even_numbers",
        "tests": """
check(even_numbers([1, 2, 3, 4, 5, 6]), [2, 4, 6], "mixed integers")
check(even_numbers([-2, -1, 0, 3]), [-2, 0], "negative and zero")
check(even_numbers([]), [], "empty list")
""",
        "total": 3,
    },

    "Q3": {
        "function": "is_palindrome",
        "tests": """
check(is_palindrome("level"), True, "palindrome")
check(is_palindrome("hello"), False, "non-palindrome")
check(is_palindrome("Aa"), False, "case-sensitive comparison")
check(is_palindrome(""), True, "empty string")
""",
        "total": 4,
    },

    "Q4": {
        "function": "remove_duplicates",
        "tests": """
check(remove_duplicates([1, 2, 1, 3, 2]), [1, 2, 3], "preserve integer order")
check(remove_duplicates(["a", "b", "a", "c"]), ["a", "b", "c"], "preserve string order")
check(remove_duplicates([]), [], "empty list")
""",
        "total": 3,
    },

    "Q5": {
        "function": "factorial",
        "tests": """
check(factorial(0), 1, "factorial zero")
check(factorial(1), 1, "factorial one")
check(factorial(5), 120, "factorial five")

try:
    factorial(-1)
    fail("negative input did not raise ValueError")
except ValueError:
    passed += 1
""",
        "total": 4,
    },

    "Q6": {
        "function": "second_largest",
        "tests": """
check(second_largest([1, 5, 3, 5, 2]), 3, "duplicates present")
check(second_largest([7, 7, 7]), None, "only one unique value")
check(second_largest([-5, -2, -10]), -5, "negative integers")
check(second_largest([1, 2]), 1, "two unique values")
""",
        "total": 4,
    },
}


def extract_code(response):
    """Extract Python code from a model response."""

    python_block = re.search(
        r"```python\s*(.*?)```",
        response,
        re.DOTALL | re.IGNORECASE,
    )

    if python_block:
        return python_block.group(1).strip()

    generic_block = re.search(
        r"```\s*(.*?)```",
        response,
        re.DOTALL,
    )

    if generic_block:
        return generic_block.group(1).strip()

    return response.strip()


def build_test_script(code, prompt_id):
    test_info = TESTS[prompt_id]
    expected_function = test_info["function"]

    return f"""
{code}

passed = 0
failures = []


def check(actual, expected, description):
    global passed

    if actual == expected:
        passed += 1
    else:
        failures.append(
            description
            + ": expected "
            + repr(expected)
            + ", got "
            + repr(actual)
        )


def fail(message):
    failures.append(message)


if "{expected_function}" not in globals():
    failures.append(
        "Required function '{expected_function}' was not defined."
    )
else:
{indent(test_info["tests"], 4)}

print(
    "__EVAL_RESULT__="
    + json.dumps(
        {{
            "passed": passed,
            "total": {test_info["total"]},
            "failures": failures,
        }}
    )
)
"""


def indent(text, spaces):
    prefix = " " * spaces
    return "\n".join(
        prefix + line if line.strip() else line
        for line in text.strip().splitlines()
    )


def evaluate_response(response, prompt_id):
    code = extract_code(response)

    if not code:
        return {
            "status": "ERROR",
            "passed": 0,
            "total": TESTS[prompt_id]["total"],
            "notes": "No code was generated.",
        }

    script = build_test_script(code, prompt_id)

    with tempfile.TemporaryDirectory() as temp_dir:
        script_path = Path(temp_dir) / "test_generated_code.py"

        # json is needed by the test harness.
        full_script = "import json\n" + script
        script_path.write_text(full_script, encoding="utf-8")

        try:
            result = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(script_path),
                ],
                capture_output=True,
                text=True,
                timeout=5,
            )

        except subprocess.TimeoutExpired:
            return {
                "status": "ERROR",
                "passed": 0,
                "total": TESTS[prompt_id]["total"],
                "notes": "Execution exceeded the 5-second timeout.",
            }

    if result.returncode != 0:
        error = result.stderr.strip()

        return {
            "status": "ERROR",
            "passed": 0,
            "total": TESTS[prompt_id]["total"],
            "notes": error[:500],
        }

    marker = "__EVAL_RESULT__="

    result_line = None

    for line in result.stdout.splitlines():
        if line.startswith(marker):
            result_line = line[len(marker):]

    if result_line is None:
        return {
            "status": "ERROR",
            "passed": 0,
            "total": TESTS[prompt_id]["total"],
            "notes": "Evaluation result could not be parsed.",
        }

    evaluation = json.loads(result_line)

    passed = evaluation["passed"]
    total = evaluation["total"]
    failures = evaluation["failures"]

    if passed == total:
        status = "PASS"
        notes = ""
    else:
        status = "FAIL"
        notes = "; ".join(failures)

    return {
        "status": status,
        "passed": passed,
        "total": total,
        "notes": notes,
    }


def main():
    if not INPUT_FILE.exists():
        print(f"ERROR: {INPUT_FILE} was not found.")
        sys.exit(1)

    with INPUT_FILE.open(
        "r",
        encoding="utf-8",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    print(f"Loaded {len(rows)} benchmark runs.")

    evaluated_rows = []

    for index, row in enumerate(rows, start=1):
        model = row["model"]
        prompt_id = row["prompt_id"]

        print(
            f"[{index}/{len(rows)}] "
            f"{model} - {prompt_id}"
        )

        evaluation = evaluate_response(
            row["response"],
            prompt_id,
        )

        row["correctness"] = (
            "1" if evaluation["status"] == "PASS" else "0"
        )

        row["evaluation_status"] = evaluation["status"]
        row["tests_passed"] = evaluation["passed"]
        row["tests_total"] = evaluation["total"]

        row["test_pass_percentage"] = round(
            (evaluation["passed"] / evaluation["total"]) * 100,
            2,
        )

        row["evaluation_notes"] = evaluation["notes"]

        evaluated_rows.append(row)

        print(
            f"    {evaluation['status']} "
            f"({evaluation['passed']}/"
            f"{evaluation['total']} tests)"
        )

    original_fields = list(rows[0].keys())

    new_fields = [
        "evaluation_status",
        "tests_passed",
        "tests_total",
        "test_pass_percentage",
        "evaluation_notes",
    ]

    fieldnames = []

    for field in original_fields + new_fields:
        if field not in fieldnames:
            fieldnames.append(field)

    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(evaluated_rows)

    print()
    print("Correctness evaluation completed.")
    print("Original file was NOT changed.")
    print("Evaluated results:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
