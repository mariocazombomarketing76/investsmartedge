#!/usr/bin/env python3
"""InvestSmartEdge quality gate. Run after build.py. Exit 1 if any FAIL.
Usage: python3 agent/qa.py [--strict]   (strict: legacy articles also FAIL on thin content)
"""
import os, re, sys, json, glob, html as H, datetime, collections
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "public")
CFG = json.load(open(os.path.join(ROOT, "agent", "config.json"), encoding="utf-8"))
Q = CFG["qa"]
STRICT = "--strict" in sys.argv
fails, warns = [], []


def F(s, m): fails.append(f"[FAIL] {s}: {m}")
def W(s, m): warns.append(f"[warn] {s}: {m}")
def txt(s): return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]*>", " ", s))).strip()


arts = {}
for f in glob.glob(os.path.join(ROOT, "agent/content/articles/*.json")):
    a = json.load(open(f, encoding="utf-8")); arts[a["slug"]] = a
pages = {}
for f in glob.glob(os.path.join(ROOT, "agent/content/pages/*.json")):
    p = json.load(open(f, encoding="utf-8")); pages[p["slug"]] = p

html_files = {os.path.basename(f)[:-5]: open(f, encoding="utf-8").read() for f in glob.glob(PUB + "/*.html") if not os.path.basename(f).startswith("google")}
valid_paths = {"/"} | {"/" + k for k in html_files if k not in ("index", "404")}
for extra in ("/style.css", "/calc.js", "/favicon.svg", "/logo-512.png", "/og-image.png", "/robots.txt", "/sitemap.xml", "/ads.txt", "/beginner-money-checklist.pdf", "/feed.xml"):
    valid_paths.add(extra)
for f in glob.glob(PUB + "/img/*"):
    valid_paths.add("/img/" + os.path.basename(f))

allowed = tuple(Q.get("extra_allowed", [])) + tuple(CFG["allowed_source_domains"])


def domain_ok(host):
    host = host.lower().lstrip("www.") if host.startswith("www.") else host.lower()
    return host.endswith(".gov") or host.endswith(".edu") or any(host == d or host.endswith("." + d) for d in allowed)


# ---- shingles for duplication
def shingles(t, n=6):
    w = re.findall(r"[a-z0-9']+", t.lower())
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


SH = {s: shingles(txt(a["body"])) for s, a in arts.items()}

inbound = collections.Counter()
for s, h in html_files.items():
    body = re.sub(r"<header.*?</header>|<footer.*?</footer>", "", h, flags=re.S)
    for m in re.finditer(r'href="(/[^"#?]*)', body):
        if m.group(1) != "/" + s:
            inbound[m.group(1)] += 1

today = datetime.date.today()
week_ago = today - datetime.timedelta(days=7)
new_this_week = [s for s, a in arts.items() if a.get("created") and datetime.date.fromisoformat(a["created"]) > week_ago]
if len(new_this_week) > Q["max_new_articles_per_week"]:
    F("site", f"{len(new_this_week)} new articles in 7 days (max {Q['max_new_articles_per_week']})")

for slug, a in sorted(arts.items()):
    s = slug; legacy = a.get("qa") == "legacy" and not STRICT
    body = a["body"]; faq = a.get("faq") or []
    full = body + " ".join(i["q"] + " " + i["a"] for i in faq)
    words = len(txt(full).split())
    sev = W if legacy else F
    pillar = bool(a.get("pillar"))
    wf = Q["pillar_min_words_fail"] if pillar else Q["min_words_fail"]
    ww = Q["pillar_min_words_warn"] if pillar else Q["min_words_warn"]
    if words < wf: sev(s, f"{words} words (< {wf}{' pillar' if pillar else ''})")
    elif words < ww: W(s, f"{words} words (< {ww} target)")
    # new standard: keyword, figures, FAQ, external links
    try:
        _hooks = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "content", "pin_hooks.json"), encoding="utf-8"))
    except Exception:
        _hooks = {}
    if a["slug"] not in _hooks: W(s, "no entry in content/pin_hooks.json (Pinterest pin hooks)")
    kw = (a.get("keyword") or "").lower().strip()
    if not kw: sev(s, "missing 'keyword' field")
    else:
        if kw not in a["title"].lower(): sev(s, f"keyword '{kw}' not in title")
        if kw not in a["description"].lower(): sev(s, f"keyword '{kw}' not in description")
        first = " ".join(txt(body).split()[:150]).lower()
        if kw not in first: sev(s, f"keyword '{kw}' not in first 150 words")
        h2t = " ".join(txt(x) for x in re.findall(r"<h2[^>]*>(.*?)</h2>", body, flags=re.S)).lower()
        if kw not in h2t: W(s, f"keyword '{kw}' not in any H2")
    figs = re.findall(r"\{\{fig:(\d+)\}\}", body)
    if len(figs) < Q["min_figures"]: sev(s, f"{len(figs)} figures (< {Q['min_figures']})")
    fp = os.path.join(ROOT, "agent/content/figures", s + ".json")
    if figs:
        if not os.path.exists(fp): F(s, "figure markers without figures spec")
        else:
            specs = json.load(open(fp, encoding="utf-8"))
            for n in figs:
                if int(n) > len(specs): F(s, f"fig {n} missing in spec"); continue
                sp = specs[int(n) - 1]
                if len(sp.get("alt", "")) < 20: F(s, f"fig {n} alt text too short")
                if not sp.get("caption"): W(s, f"fig {n} has no caption")
    if len(faq) < Q["min_faq"]: sev(s, f"{len(faq)} FAQ items (< {Q['min_faq']})")
    for i in faq:
        if len(txt(i["a"]).split()) < 25: W(s, "short FAQ answer: " + i["q"][:40])
    ext = {l for l in re.findall(r'href="(https?://[^"]+)"', body + " ".join(i["a"] for i in faq)) if "investsmartedge.com" not in l}
    if len(ext) < Q["min_external_links"]: sev(s, f"{len(ext)} external links in text (< {Q['min_external_links']})")
    # headings
    h2 = re.findall(r"<h2[ >]", body)
    if len(h2) < Q["min_h2"]: sev(s, f"{len(h2)} H2 (< {Q['min_h2']})")
    if re.search(r"<h1", body): F(s, "H1 inside body")
    levels = [int(x) for x in re.findall(r"<h([2-4])[ >]", body)]
    for i in range(1, len(levels)):
        if levels[i] - levels[i - 1] > 1: F(s, "heading level skipped"); break
    # links
    internal = set(re.findall(r'href="(/[^"#?]*)"', body + " ".join(i["a"] for i in faq)))
    internal = {l for l in internal if l != "/"}
    bad = [l for l in internal if l not in valid_paths]
    if bad: F(s, f"broken internal links {bad}")
    if len(internal) < Q["min_internal_links_fail"]: sev(s, f"{len(internal)} internal links")
    elif len(internal) < Q["min_internal_links_warn"]: W(s, f"{len(internal)} internal links (<{Q['min_internal_links_warn']})")
    if slug in internal: F(s, "links to itself")
    # sources
    src = a.get("sources", [])
    good = [x for x in src if domain_ok(urlparse(x["url"]).netloc)]
    if len(good) < Q["min_sources"]: sev(s, f"{len(good)} authoritative sources (< {Q['min_sources']})")
    for x in src:
        if not x["url"].startswith("https://"): F(s, f"source not https: {x['url']}")
        if not domain_ok(urlparse(x["url"]).netloc): W(s, f"source domain not allowlisted: {x['url']}")
    # meta
    t = a.get("seo_title") or (a["title"] + " | " + CFG["site_name"] if len(a["title"]) + len(CFG["site_name"]) + 3 <= 66 else a["title"])
    if not (Q["title_min"] <= len(t) <= Q["title_max"]): F(s, f"title length {len(t)}")
    d = a["description"]
    if not (Q["desc_min"] <= len(d) <= Q["desc_max"]): F(s, f"description length {len(d)}")
    # banned
    low = txt(body).lower()
    for ph in CFG["banned_phrases"]:
        if ph in low: F(s, f"banned phrase '{ph}'")
    if "<script" in body.lower(): F(s, "script in article body")
    if re.search(r"(?i)lorem ipsum|TODO|EDITA|\[insert", body): F(s, "placeholder text")
    # dates
    try:
        p, u = datetime.date.fromisoformat(a["published"]), datetime.date.fromisoformat(a["updated"])
        if u < p: F(s, "updated < published")
        if p > today: F(s, "published in future")
    except Exception: F(s, "bad dates")
    # duplication
    for o in arts:
        if o <= s: continue
        inter = len(SH[s] & SH[o]); mn = min(len(SH[s]), len(SH[o])) or 1
        if inter / mn > Q["max_similarity"]: F(s, f"{inter/mn:.0%} similar to {o}")
    # built page checks
    h = html_files.get(s)
    if not h: F(s, "not built"); continue
    if len(re.findall(r"<h1[ >]", h)) != 1: F(s, "built page must have exactly 1 H1")
    if f'rel="canonical" href="{CFG["site_url"]}/{s}"' not in h: F(s, "canonical missing/wrong")
    for m in re.finditer(r"<img [^>]*>", h):
        tag = m.group(0)
        if "alt=" not in tag: F(s, "img without alt")
        if "width=" not in tag or "height=" not in tag: F(s, "img without width/height")
    if "<figure class=\"hero-img\">" not in h: F(s, "no hero image")
    if "Sources and further reading" not in h and src: F(s, "sources section missing")
    if "not financial advice" not in h.lower(): F(s, "disclaimer missing")
    ldblocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, flags=re.S)
    if not ldblocks: F(s, "no JSON-LD")
    for b in ldblocks:
        try: json.loads(b)
        except Exception: F(s, "invalid JSON-LD")
    if inbound[f"/{s}"] < 2: W(s, f"only {inbound['/'+s]} inbound links (orphan risk)")
    if not os.path.exists(os.path.join(PUB, "img", s + ".jpg")): F(s, "hero image file missing")

# slugs unique titles / descriptions
for key in ("title", "description"):
    c = collections.Counter(a[key] for a in arts.values())
    for v, n in c.items():
        if n > 1: F("site", f"duplicate {key}: {v[:50]}")

# pages
for slug, p in pages.items():
    h = html_files.get(slug)
    if not h: F(slug, "page not built"); continue
    if len(re.findall(r"<h1[ >]", h)) != 1: F(slug, "page must have exactly 1 H1")
    if re.search(r"EDITA|TODO|lorem ipsum", p["body"], flags=re.I): F(slug, "placeholder in page")
    for l in set(re.findall(r'href="(/[^"#?]*)"', h)):
        if l not in valid_paths: F(slug, f"broken link {l}")
    if p.get("kind") == "tool" and "/calc.js" not in h: F(slug, "calculator without calc.js")

# newsletter form: at most one per page (Brevo script uses fixed ids)
for k,h in html_files.items():
    n=h.count('id="sib-form"')
    if n>1: F(k, f"{n} newsletter forms on one page")
    if n==1 and "sibforms.com/serve/" not in h: F(k, "newsletter form without action URL")

# sitemap vs pages
sm = open(os.path.join(PUB, "sitemap.xml")).read()
for k in html_files:
    if k in ("404",): continue
    loc = CFG["site_url"] + ("/" if k == "index" else "/" + k)
    if f"<loc>{loc}</loc>" not in sm: F("sitemap", f"{loc} missing")
for loc in re.findall(r"<loc>(.*?)</loc>", sm):
    path = loc.replace(CFG["site_url"], "") or "/"
    if path not in valid_paths: F("sitemap", f"{loc} does not exist")

# robots / ads
if "Sitemap:" not in open(os.path.join(PUB, "robots.txt")).read(): F("robots", "sitemap line missing")

print(f"\nArticles: {len(arts)} | pages: {len(pages)} | strict={STRICT}")
wc = sorted((len(txt(a['body']).split()), s) for s, a in arts.items())
print("Thinnest:", ", ".join(f"{s}({n})" for n, s in wc[:5]))
for x in warns: print(x)
for x in fails: print(x)
print(f"\nRESULT: {len(fails)} FAIL, {len(warns)} warnings")
sys.exit(1 if fails else 0)
