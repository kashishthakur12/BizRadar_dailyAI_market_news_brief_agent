from rapidfuzz import fuzz, utils
from .db import connect

def norm_url(url):
    base, _, query = url.partition("?")
    keep = [p for p in query.split("&") if p and not p.startswith(("utm_", "ref="))]
    return base.rstrip("/") + ("?" + "&".join(keep) if keep else "")

def dedupe(items):
    with connect() as con:
        rows = con.execute("SELECT url,title FROM items").fetchall()
    urls = {r["url"] for r in rows}
    titles = [r["title"] for r in rows]
    fresh = []
    for i in items:
        i["url"] = norm_url(i["url"])
        similar = any(fuzz.token_sort_ratio(i["title"], t, processor=utils.default_process) >= 90
                      for t in titles)
        if i["url"] not in urls and not similar:
            fresh.append(i)
            urls.add(i["url"])
            titles.append(i["title"])
    return fresh
