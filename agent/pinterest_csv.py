#!/usr/bin/env python3
"""Build a CSV for Pinterest 'Bulk create Pins' (Settings -> Import content -> Upload .csv).
Columns follow Pinterest's official guide: Title, Media URL, Pinterest board, Description, Link, Publish date, Keywords.
Usage: python3 agent/pinterest_csv.py [--start 2027-01-02] [--all]
Only slugs not yet listed in agent/social/pinterest-exported.json are included (unless --all). The owner uploads the file himself.
Pins are scheduled 2 per day (14:00 and 01:00 UTC); variant A of every article first, then variant B (so the two pins of one article are far apart).
Link URLs carry utm tags (campaign pin-a / pin-b) so Google Analytics can compare the variants."""
import os, sys, json, csv, glob, datetime, argparse
AG = os.path.dirname(os.path.abspath(__file__))
SITE = "https://investsmartedge.com"
ap = argparse.ArgumentParser(); ap.add_argument("--start"); ap.add_argument("--all", action="store_true")
args = ap.parse_args()
start = datetime.date.fromisoformat(args.start) if args.start else datetime.date.today() + datetime.timedelta(days=2)
hooks = json.load(open(os.path.join(AG, "content", "pin_hooks.json"), encoding="utf-8"))
exp_f = os.path.join(AG, "social", "pinterest-exported.json")
done = set(json.load(open(exp_f))) if os.path.exists(exp_f) and not args.all else set()
arts = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(AG, "content", "articles", "*.json")))]
arts = [a for a in arts if a["slug"] in hooks and (args.all or a["slug"] not in done)]
trim = lambda t, n: t if len(t) <= n else t[: n - 1].rsplit(" ", 1)[0].rstrip(",;:") + "."
rows = []
for v in "AB":
    for a in arts:
        h = hooks[a["slug"]]
        if v == "A":
            title = a["title"]; media = f"{SITE}/pins/{a['slug']}-a.jpg"
            desc = trim(a["description"], 450) + " Free beginner guide on InvestSmartEdge."
        else:
            title = h["titleB"]; media = f"{SITE}/pins/{a['slug']}-b.jpg"
            desc = trim(h["B"]["sub"] + ". " + a["description"], 450) + " Read the full guide on InvestSmartEdge."
        link = f"{SITE}/{a['slug']}?utm_source=pinterest&utm_medium=social&utm_campaign=pin-{v.lower()}"
        kws = [a.get("keyword", ""), a["tag"].lower(), "beginner investing", "personal finance", "money tips"]
        rows.append([trim(title, 100), media, h["board"], trim(desc, 500), link, None, ", ".join(dict.fromkeys(k for k in kws if k))])
slots = ["T14:00:00", "T01:00:00"]
for i, r in enumerate(rows):
    day = start + datetime.timedelta(days=(i // 2) + (1 if i % 2 else 0))
    r[5] = day.isoformat() + slots[i % 2]
out = os.path.join(AG, "social", f"pinterest-bulk-{start.isoformat()}.csv")
with open(out, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["Title", "Media URL", "Pinterest board", "Description", "Link", "Publish date", "Keywords"]); w.writerows(rows)
if not args.all:
    json.dump(sorted(done | {a["slug"] for a in arts}), open(exp_f, "w"), indent=1)
print(f"{len(rows)} pins -> {out}; last publish {rows[-1][5] if rows else '-'}")
