import yaml
from dotenv import load_dotenv
from radar.db import connect
from radar.classify import classify
from radar.brief import make_brief

load_dotenv()
with open("sources.yaml") as f:
    hints = {s["name"]: s["region"] for s in yaml.safe_load(f)["rss"]}
hints.update({"Grants.gov": "US", "SAM.gov": "US"})

with connect() as con:
    items = [dict(r) for r in con.execute("SELECT * FROM items")]
for i in items:
    i["region_hint"] = hints.get(i["source"], "")

classify(items)
with connect() as con:
    con.executemany("""UPDATE items SET sector=:sector, region=:region, score=:score,
        reason=:reason, method=:method, briefed=0 WHERE id=:id""", items)
print(make_brief())