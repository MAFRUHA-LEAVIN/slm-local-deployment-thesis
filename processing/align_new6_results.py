import csv

old_path = "final-results/university_84_combined.csv"
new_path = "final-results/new6_36.csv"
out_path = "final-results/new6_36_aligned.csv"

with open(old_path, encoding="utf-8") as f:
    old_reader = csv.DictReader(f)
    target_header = old_reader.fieldnames

with open(new_path, encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

for row in rows:
    row["inference_method"] = "Ollama"

with open(out_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=target_header)
    writer.writeheader()
    writer.writerows(rows)

print("Created:", out_path)
print("Rows:", len(rows))
print("Columns:", len(target_header))
