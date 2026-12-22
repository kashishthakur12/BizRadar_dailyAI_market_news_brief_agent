import csv

with open("labels.csv", newline="", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))

sectors = {"h": "Healthcare", "e": "Education", "m": "Manufacturing", "f": "Fintech", "o": "Other"}

def ask(question, allowed):
    while True:
        a = input(question).strip().lower()
        if a in allowed:
            return a

for n, r in enumerate(rows, 1):
    if r["my_sector"] and r["my_score"]:
        continue
    print(f"\n[{n}/{len(rows)}] {r['title']}\n{r['summary'][:400]}\n{r['url']}")
    r["my_sector"] = sectors[ask("h=Healthcare e=Education m=Manufacturing f=Fintech o=Other: ", sectors)]
    r["my_score"] = ask("Score 1-5: ", set("12345"))
    with open("labels.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

print("\nDone. Now run: python evaluate.py report")