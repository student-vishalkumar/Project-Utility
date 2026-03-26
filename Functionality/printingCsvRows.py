import csv

input_file = "LoadTest_1000vUsers_30122025.jtl"
with open(input_file, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

length = len(rows)
print(length)

with open("outputCSVRows.txt", "w") as f:
    for item in rows:
        f.write(str(item) + "\n")