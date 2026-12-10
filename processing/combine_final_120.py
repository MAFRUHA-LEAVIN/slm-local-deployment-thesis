import csv
from collections import Counter

old_path = "final-results/university_84_combined.csv"
new_path = "final-results/new6_36_aligned.csv"
out_path = "final-results/university_120_combined.csv"

with open(old_path, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    old_rows = list(reader)
    fieldnames = reader.fieldnames

with open(new_path, encoding="utf-8") as f:
    new_rows = list(csv.DictReader(f))

all_rows = old_rows + new_rows

with open(out_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_rows)

print("Created:", out_path)
print("Total rows:", len(all_rows))
print("Statuses:", Counter(r["status"] for r in all_rows))
print("Unique models:", len(set(r["model"] for r in all_rows)))
print("Model counts:", Counter(r["model"] for r in all_rows))
print("Prompt counts:", Counter(r["prompt_id"] for r in all_rows))
print(
    "Inference methods:",
    Counter(r["inference_method"] for r in all_rows),
)
