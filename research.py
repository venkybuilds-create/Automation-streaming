"""Stage 1: free trend signals (YouTube autocomplete) + your manual reference notes."""
import os, statistics
import requests
from common import ROOT, cfg, stage, write_json, read_json

def suggest(q):
    try:
        r = requests.get("https://suggestqueries.google.com/complete/search",
                         params={"client": "firefox", "ds": "yt", "q": q}, timeout=15)
        return r.json()[1][:8]
    except Exception:
        return []

def notes():
    p = ROOT / "reference_notes.md"
    return p.read_text(encoding="utf-8")[:3000] if p.exists() else ""

def outliers(rows):
    groups = {}
    for row in rows:
        owner = row.get("ownerUsername")
        views = row.get("videoViewCount", row.get("videoPlayCount"))
        if owner and isinstance(views, (int, float)) and views >= 0:
            groups.setdefault(owner, []).append((views, row))
    result = []
    for owner, items in groups.items():
        if len(items) < 10:
            continue
        for views, row in items:
            baseline = statistics.median(v for v, other in items if other is not row)
            if baseline > 0 and views >= 10 * baseline:
                result.append({"account": owner, "ratio": round(views / baseline, 2),
                               "caption": str(row.get("caption") or "")[:500],
                               "url": row.get("url")})
    return sorted(result, key=lambda r: r["ratio"], reverse=True)

def competitor_research():
    # Consume an explicitly configured, completed Apify dataset; never launch paid jobs.
    dataset = os.environ.get("APIFY_DATASET_ID")
    token = os.environ.get("APIFY_TOKEN")
    if not dataset or not token:
        return None
    response = requests.get(
        f"https://api.apify.com/v2/datasets/{dataset}/items",
        headers={"Authorization": f"Bearer {token}"},
        params={"limit": 300, "clean": "true"}, timeout=30)
    response.raise_for_status()
    return outliers(response.json())

def run(run_id):
    c = cfg()
    with stage("research", run_id) as rec:
        topics = {}
        for seed in c["tech_seeds"][:4]:
            topics[seed] = suggest(seed + " 2026")
        for seed in ["telugu motivational", "telugu mythology stories", "telugu rhymes for kids"]:
            topics[seed] = suggest(seed)
        write_json("topics.json", topics)
        rec["seeds"] = len(topics)
        hits = competitor_research()
        if hits is not None:
            write_json("competitor_outliers.json", hits)
        rec["competitor_status"] = "not_configured" if hits is None else "ok"
        rec["outliers"] = len(hits or [])
    return topics
