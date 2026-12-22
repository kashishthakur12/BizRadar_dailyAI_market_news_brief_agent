import csv, sys
from collections import Counter
from radar.db import connect

def export():
    with connect() as con:
        rows = con.execute("SELECT id,title,summary,url FROM items ORDER BY RANDOM() LIMIT 40").fetchall()
    with open("labels.csv", "x", newline="", encoding="utf-8-sig") as f:  # never overwrites
        w = csv.writer(f)
        w.writerow(["id", "title", "summary", "url", "my_sector", "my_score"])
        w.writerows([*r, "", ""] for r in rows)
    print(f"Wrote {len(rows)} items to labels.csv")

def report():
    with open("labels.csv", newline="", encoding="utf-8-sig") as f, connect() as con:
        pairs = []
        for h in csv.DictReader(f):
            if h["my_sector"].strip() and h["my_score"].strip():
                a = con.execute("SELECT sector,score,method FROM items WHERE id=?", (h["id"],)).fetchone()
                pairs.append((h["my_sector"].strip().title(), int(h["my_score"]), a))
    n = len(pairs)
    if not n:
        sys.exit("Fill in my_sector and my_score first.")
    mine = Counter(p[0] for p in pairs)
    agent = Counter(p[2]["sector"] for p in pairs)
    po = sum(p[0] == p[2]["sector"] for p in pairs) / n
    pe = sum(mine[k] * agent[k] for k in mine) / n**2
    diff = [abs(p[1] - p[2]["score"]) for p in pairs]
    print(f"Items: {n}  methods: {dict(Counter(p[2]['method'] for p in pairs))}")
    print(f"Sector accuracy: {po:.0%}   Cohen's kappa: {(po-pe)/(1-pe) if pe < 1 else 1:.2f}")
    print(f"Score exact: {diff.count(0)/n:.0%}  within 1: {sum(d <= 1 for d in diff)/n:.0%}  MAE: {sum(diff)/n:.2f}")
    print("Sector disagreements (mine -> agent):")
    for (m, a), c in Counter((p[0], p[2]["sector"]) for p in pairs if p[0] != p[2]["sector"]).most_common():
        print(f"  {m} -> {a}: {c}")

if __name__ == "__main__":
    {"export": export, "report": report}[sys.argv[1]]()
