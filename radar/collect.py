import os, re, html, datetime as dt
import feedparser, requests, yaml

UA = {"User-Agent": "BizRadar/1.0 (student project)"}

def clean(text):
    """Strip HTML and remove personal contact details before anything is stored."""
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    text = re.sub(r"\S+@\S+\.\w+", "[removed]", text)
    text = re.sub(r"\+?\d[\d\s()-]{8,}\d", "[removed]", text)
    return " ".join(text.split())[:800]

def item(source, title, url, summary="", region=""):
    return {"source": source, "title": clean(title), "url": url,
            "summary": clean(summary), "region_hint": region}

def rss():
    with open("sources.yaml") as f:
        feeds = yaml.safe_load(f)["rss"]
    for s in feeds:
        try:
            r = requests.get(s["url"], headers=UA, timeout=20)
            r.raise_for_status()
            got = [item(s["name"], e.title, e.link, e.get("summary"), s["region"])
                   for e in feedparser.parse(r.content).entries[:30]]
            print(f"  {s['name']}: {len(got)}")
            yield from got
        except Exception as ex:
            print(f"  {s['name']} failed: {ex}")

def grants_gov():
    r = requests.post("https://api.grants.gov/v1/api/search2", headers=UA, timeout=30,
        json={"keyword": "artificial intelligence", "rows": 30, "oppStatuses": "posted"})
    r.raise_for_status()
    return [item("Grants.gov", o["title"], f"https://www.grants.gov/search-results-detail/{o['id']}",
                 f"US funding opportunity from {o.get('agency', '')}", "US")
            for o in r.json()["data"]["oppHits"]]

def remotive():
    r = requests.get("https://remotive.com/api/remote-jobs", headers=UA, timeout=30,
                     params={"search": "machine learning", "limit": 30})
    r.raise_for_status()
    return [item("Remotive", f"{j['company_name']} is hiring: {j['title']}", j["url"],
                 j.get("description")) for j in r.json()["jobs"][:30]]

def sam_gov():
    key = os.getenv("SAM_API_KEY")
    if not key:
        return []
    today = dt.date.today()
    r = requests.get("https://api.sam.gov/opportunities/v2/search", headers=UA, timeout=30,
        params={"api_key": key, "title": "artificial intelligence", "limit": 30,
                "postedFrom": (today - dt.timedelta(days=30)).strftime("%m/%d/%Y"),
                "postedTo": today.strftime("%m/%d/%Y")})
    r.raise_for_status()
    return [item("SAM.gov", o["title"], o["uiLink"],
                 f"US government tender: {o.get('fullParentPathName', '')}", "US")
            for o in r.json().get("opportunitiesData", [])]

def collect_all():
    items = list(rss())
    for fn in (grants_gov, remotive, sam_gov):
        try:
            got = fn()
            print(f"  {fn.__name__}: {len(got)}")
            items += got
        except Exception as ex:
            # print only the error type so API keys in URLs are not logged
            print(f"  {fn.__name__} failed: {type(ex).__name__}")
    return items
