import csv
from pathlib import Path

folders = [
    "mamba_run_20261007_161958",
    "mamba_run_20261007_165645",
    "mamba_run_20261007_165656",
    "mamba_run_20261007_165707",
    "mamba_run_20261007_165720",
    "mamba_run_20261007_165734",
]

out_dir = Path("results/mamba_final")
out_dir.mkdir(parents=True, exist_ok=True)

rows = []
fieldnames = None

for folder in folders:
    path = (
        Path("results")
        / folder
        / "benchmark_results.csv"
    )

    with path.open(
        newline="",
        encoding="utf-8",
    ) as f:
        reader = csv.DictReader(f)

        if fieldnames is None:
            fieldnames = reader.fieldnames

        rows.extend(reader)

rows.sort(key=lambda r: r["prompt_id"])

out_path = out_dir / "benchmark_results.csv"

with out_path.open(
    "w",
    newline="",
    encoding="utf-8",
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=fieldnames,
    )
    writer.writeheader()
    writer.writerows(rows)

print("Merged rows:", len(rows))
print("Saved:", out_path)
