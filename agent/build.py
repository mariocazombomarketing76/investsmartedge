#!/usr/bin/env python3
"""InvestSmartEdge static site generator.

Reads agent/content/{articles,pages}/*.json and agent/assets/*, writes the site to public/.
Run:  python3 agent/build.py
"""
import os, re, json, math, shutil, glob, hashlib, html as H, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AG = os.path.join(ROOT, "agent")
PUB = os.path.join(ROOT, "public")
CFG = json.load(open(os.path.join(AG, "config.json"), encoding="utf-8"))
SITE, NAME = CFG["site_url"], CFG["site_name"]
AUTHOR = CFG["author_name"]
CATS = CFG["categories"]
NAV = [tuple(x) for x in CFG["nav"]]


def fmt_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B %-d, %Y")


def txt(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]*>", " ", s))).strip()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def load(kind):
    out = []
    for f in sorted(glob.glob(os.path.join(AG, "content", kind, "*.json"))):
        out.append(json.load(open(f, encoding="utf-8")))
    return out


ARTS = load("articles")
ARTS.sort(key=lambda a: (a["published"], a["slug"]), reverse=True)
PAGES = load("pages")
ARTBY = {a["slug"]: a for a in ARTS}

# ---------------------------------------------------------------- images
def font(sz, bold=True):
    names = ["Inter-Bold.otf", "Inter-SemiBold.otf"] if bold else ["Inter-Regular.otf"]
    cands = []
    for n in names:
        cands += glob.glob("/usr/share/fonts/**/" + n, recursive=True)
    cands += glob.glob("/usr/share/fonts/truetype/**/*.ttf", recursive=True)
    from PIL import ImageFont
    for p in cands:
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            pass
    return ImageFont.load_default()


def wrap_text(d, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


PALETTE = {"Personal Finance": ((6, 78, 59), (13, 148, 136)), "Investing Basics": ((15, 36, 90), (37, 99, 235))}


def make_images(a):
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(PUB, "img"), exist_ok=True)
    key = hashlib.md5((a["title"] + a["tag"]).encode()).hexdigest()
    cache_f = os.path.join(AG, "imgcache.json")
    cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
    big = os.path.join(PUB, "img", a["slug"] + ".jpg")
    if cache.get(a["slug"]) == key and os.path.exists(big):
        return
    c1, c2 = PALETTE.get(a["tag"], PALETTE["Investing Basics"])
    W, Hh = 1200, 630
    im = Image.new("RGB", (W, Hh), c1)
    d = ImageDraw.Draw(im)
    for y in range(Hh):
        t = y / Hh
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    # decorative rising line
    pts = [(700, 560), (820, 470), (930, 520), (1040, 380), (1130, 300)]
    d.line(pts, fill=(245, 158, 11), width=12, joint="curve")
    for p in pts:
        d.ellipse([p[0] - 11, p[1] - 11, p[0] + 11, p[1] + 11], fill=(245, 158, 11))
    d.text((70, 70), a["tag"].upper(), font=font(30), fill=(253, 230, 138))
    tf = font(66)
    lines = wrap_text(d, a["title"], tf, 1000)
    while len(lines) > 4:
        tf = font(max(40, tf.size - 6)); lines = wrap_text(d, a["title"], tf, 1000)
    y = 140
    for ln in lines:
        d.text((70, y), ln, font=tf, fill="white"); y += int(tf.size * 1.25)
    d.text((70, 550), NAME, font=font(38), fill=(209, 250, 229))
    im.save(big, "JPEG", quality=84, optimize=True, progressive=True)
    im.resize((600, 315)).save(os.path.join(PUB, "img", a["slug"] + "-sm.jpg"), "JPEG", quality=80, optimize=True)
    cache[a["slug"]] = key
    json.dump(cache, open(cache_f, "w"), indent=1)


# ---------------------------------------------------------------- templates
def ext_rel(html):
    def fix(m):
        tag = m.group(0)
        if "rel=" in tag or not re.search(r'href="https?://', tag):
            return tag
        return tag[:-1] + ' rel="noopener noreferrer">'
    return re.sub(r"<a [^>]*>", fix, html)


def head(title, desc, path, otype="website", ld=None, noindex=False, image=None):
    canon = SITE + path
    robots = "noindex,follow" if noindex else "index,follow,max-image-preview:large"
    img = image or SITE + "/og-image.png"
    ldh = "".join('<script type="application/ld+json">%s</script>\n' % json.dumps(x, ensure_ascii=False) for x in (ld or []))
    t, d = H.escape(title, quote=True), H.escape(desc, quote=True)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#0b6b4f">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:site_name" content="{NAME}">
<meta property="og:locale" content="en_US">
<meta property="og:type" content="{otype}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{t}">
<meta name="twitter:description" content="{d}">
<meta name="twitter:image" content="{img}">
<link rel="stylesheet" href="/style.css">
<!-- ADSENSE: after approval, paste the Google ads script here -->
{ldh}</head>
'''


def header(active):
    items = "".join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == active else "", l) for u, l in NAV)
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="logo" href="/" aria-label="{NAME} home">Invest<span>Smart</span>Edge</a>
<nav aria-label="Main">{items}</nav>
</div></header>
<main id="main">
'''


FOOT = f'''
</main>
<footer class="site-footer"><div class="wrap">
<a href="/">Home</a><a href="/guides">Guides</a><a href="/calculators">Calculators</a><a href="/free-checklist">Free Checklist</a><a href="/about">About</a><a href="/editorial-policy">Editorial Policy</a><a href="/contact">Contact</a><a href="/privacy">Privacy Policy</a><a href="/terms">Terms</a><a href="/disclaimer">Disclaimer &amp; Affiliate Disclosure</a>
<p>&copy; 2026 {NAME}. Educational content only. We are not financial advisors. Investing involves risk, including the possible loss of money.</p>
</div></footer>
</body>
</html>
'''
DISC = '<div class="disclaimer"><strong>Educational content, not financial advice.</strong> InvestSmartEdge is not a registered investment advisor. Past performance does not guarantee future results. Consider your own situation or speak with a licensed professional before investing. Read our <a href="/editorial-policy">editorial policy</a> and <a href="/disclaimer">disclosure</a>.</div>'

SITEMAP = []


def write(path, html, fname=None, index=True, prio="0.6", lastmod=None):
    fn = fname or ("index.html" if path == "/" else path.strip("/") + ".html")
    open(os.path.join(PUB, fn), "w", encoding="utf-8").write(html)
    if index:
        SITEMAP.append((path, prio, lastmod or max([a["updated"] for a in ARTS] + ["2026-01-01"])))



FORM_ACTION = "https://8c2431f6.sibforms.com/serve/MUIFAL1MYb4H-bI274HVNBRaut6jUJvfGKe-tI3aF5S8DDRUnHNVle9O4pgGbs-e4elNrslLwsO699VeNX9Or-suuBUugEa2RDB6Wu2bwf9By6JHA9ztsrlwiUo1Zqmr23pXbWMaAwU71wOlsExMBrMkB6uYo0iBVKKKXRn1XzVHmJwNq9N7CVZ2OtS7OSPk67poL2wIXBpDo4kQyw=="


def newsletter_form(title="Get the free Beginner Money Checklist", text="Join the InvestSmartEdge newsletter. We will email you the 10-step checklist and send practical, beginner-friendly money guides. No spam, unsubscribe anytime."):
    """Brevo subscription form. Use at most ONCE per page (the Brevo script relies on fixed element ids)."""
    return f"""<section class="nl" aria-labelledby="nl-title"><div class="wrap narrow">
<style>:where(.sib-form-message-panel){{display:none}}:where(.sib-form-message-panel .sib-notification__icon){{width:20px;height:20px}}</style>
<link rel="stylesheet" href="https://sibforms.com/forms/end-form/build/sib-styles.css">
<div class="sib-form nl-box"><div id="sib-form-container" class="sib-form-container">
<div id="error-message" role="alert" aria-atomic="true" class="sib-form-message-panel" style="font-family:Helvetica,sans-serif;font-size:16px;text-align:left;color:#661d1d;background-color:#ffeded;border-color:#ff4949;border-radius:3px;max-width:540px;"><div class="sib-form-message-panel__text sib-form-message-panel__text--center"><span class="sib-form-message-panel__inner-text">Your subscription could not be saved. Please try again.</span></div></div>
<div id="success-message" role="status" aria-atomic="true" class="sib-form-message-panel" style="font-family:Helvetica,sans-serif;font-size:16px;text-align:left;color:#085229;background-color:#e7faf0;border-color:#13ce66;border-radius:3px;max-width:540px;"><div class="sib-form-message-panel__text sib-form-message-panel__text--center"><span class="sib-form-message-panel__inner-text">Almost done! Check your inbox and click the confirmation link to get your free Beginner Money Checklist. If you do not see the email, check your spam folder.</span></div></div>
<div id="sib-container" class="sib-container--large sib-container--vertical" style="max-width:540px;text-align:center;background-color:rgba(255,255,255,1);border-width:1px;border-style:solid;border-color:#C0CCD9;border-radius:8px;direction:ltr">
<form id="sib-form" method="POST" action="{FORM_ACTION}" data-type="subscription">
<div style="padding:8px 0"><div class="sib-form-block" style="font-family:Helvetica,sans-serif;font-size:24px;font-weight:700;text-align:left;color:#0f172a;background-color:transparent"><h2 id="nl-title" style="margin:0;font-size:24px">{title}</h2></div></div>
<div style="padding:8px 0"><div class="sib-form-block" style="font-family:Helvetica,sans-serif;font-size:16px;text-align:left;color:#3C4858;background-color:transparent"><div class="sib-text-form-block"><p>{text}</p></div></div></div>
<div style="padding:8px 0"><div class="sib-input sib-form-block"><div class="form__entry entry_block"><div class="form__label-row">
<label class="entry__label" style="font-weight:700;text-align:left;font-family:Helvetica,sans-serif;font-size:16px;color:#3c4858" for="EMAIL" data-required="*">Your email address</label>
<div class="entry__field"><input aria-describedby="sib-field-help" class="input" type="text" inputmode="email" id="EMAIL" name="EMAIL" autocomplete="email" value="" placeholder="you@example.com" data-required="true" required></div></div>
<div id="sib-field-error" class="entry__error entry__error--primary" style="font-family:Helvetica,sans-serif;font-size:16px;text-align:left;color:#661d1d;background-color:#ffeded;border-color:#ff4949;border-radius:3px"></div>
<div id="sib-field-help" class="entry__specification" style="font-family:Helvetica,sans-serif;font-size:12px;text-align:left;color:#64748b">We will send a confirmation link. By subscribing you agree to receive emails from InvestSmartEdge. See our <a href="/privacy">Privacy Policy</a>.</div></div></div></div>
<div style="padding:8px 0"><div class="sib-form-block" style="text-align:left"><button class="sib-form-block__button sib-form-block__button-with-loader" style="font-family:Helvetica,sans-serif;font-size:16px;font-weight:700;text-align:left;color:#FFFFFF;background-color:#0b6b4f;border-width:0px;border-radius:6px" form="sib-form" type="submit">Send me the checklist</button></div></div>
<input type="text" name="email_address_check" value="" class="input--hidden" tabindex="-1" autocomplete="off" aria-hidden="true">
<input type="hidden" name="locale" value="en">
</form></div></div></div>
<script>window.REQUIRED_CODE_ERROR_MESSAGE='Please choose a country code';window.LOCALE='en';window.EMAIL_INVALID_MESSAGE=window.SMS_INVALID_MESSAGE="The information provided is invalid. Please review the field format and try again.";window.REQUIRED_ERROR_MESSAGE="This field cannot be left blank.";window.GENERIC_INVALID_MESSAGE="The information provided is invalid. Please review the field format and try again.";window.INVALID_NUMBER="The information provided is invalid. Please review the field format and try again.";window.INVALID_DATE="Please enter a valid date";window.REQUIRED_MULTISELECT_MESSAGE='Please select at least 1 option';window.translation={{common:{{selectedList:'{{quantity}} list selected',selectedLists:'{{quantity}} lists selected',selectedOption:'{{quantity}} selected',selectedOptions:'{{quantity}} selected'}}}};var AUTOHIDE=Boolean(0);</script>
<script defer src="https://sibforms.com/forms/end-form/build/main.js"></script>
</div></section>"""


def seo_title(a):
    if a.get("seo_title"):
        return a["seo_title"]
    t = a["title"]
    return f"{t} | {NAME}" if len(t) + len(NAME) + 3 <= 66 else t


def card(a):
    return (f'<div class="card"><a class="thumb" href="/{a["slug"]}" tabindex="-1" aria-hidden="true"><img src="/img/{a["slug"]}-sm.jpg" width="600" height="315" alt="" loading="lazy" decoding="async"></a>'
            f'<span class="tag">{a["tag"]}</span><h3><a href="/{a["slug"]}">{H.escape(a["title"])}</a></h3><p>{H.escape(a["description"])}</p></div>')


def crumb_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(items)]}


def build_article(a):
    make_images(a)
    inner = ext_rel(a["body"])
    heads = []

    def addid(m):
        t = txt(m.group(1)); i = slugify(t); heads.append((i, t))
        return f'<h2 id="{i}">{m.group(1)}</h2>'
    inner = re.sub(r"<h2>(.*?)</h2>", addid, inner, flags=re.S)
    toc = ""
    if len(heads) >= 3:
        toc = '<nav class="toc" aria-label="Table of contents"><strong>In this article</strong><ol>' + "".join(f'<li><a href="#{i}">{H.escape(t)}</a></li>' for i, t in heads) + "</ol></nav>"
    mins = max(2, math.ceil(len(txt(inner).split()) / 200))
    same = [x for x in ARTS if x["slug"] != a["slug"] and x["tag"] == a["tag"]]
    other = [x for x in ARTS if x["slug"] != a["slug"] and x["tag"] != a["tag"]]
    idx = ARTS.index(a)
    if same:
        k = idx % len(same); same = same[k:] + same[:k]
    if other:
        k = idx % len(other); other = other[k:] + other[:k]
    rel = (same[:2] + other[:1])[:3]
    related = '<aside class="related" aria-label="Related guides"><h2>Keep reading</h2><div class="grid">' + "".join(card(x) for x in rel) + "</div></aside>"
    srcs = ""
    if a.get("sources"):
        srcs = '<section class="sources"><h2 id="sources">Sources and further reading</h2><ul>' + "".join(
            f'<li><a href="{s["url"]}" rel="noopener noreferrer">{H.escape(s["title"])}</a></li>' for s in a["sources"]) + "</ul></section>"
    path = "/" + a["slug"]
    crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; <a href="/guides">Guides</a> &rsaquo; <span aria-current="page">{H.escape(a["title"])}</span></nav>'
    img = f'{SITE}/img/{a["slug"]}.jpg'
    upd = f' &middot; Updated {fmt_date(a["updated"])}' if a["updated"] != a["published"] else ""
    body = f'''<div class="wrap narrow"><article>
{crumbs}
<p class="tag" style="margin-top:20px">{a["tag"]}</p>
<h1>{H.escape(a["title"])}</h1>
<p class="meta">By <a href="/editorial-policy">{AUTHOR}</a> &middot; Published {fmt_date(a["published"])}{upd} &middot; {mins} min read</p>
<figure class="hero-img"><img src="/img/{a["slug"]}.jpg" width="1200" height="630" alt="{H.escape(a["title"], quote=True)}" fetchpriority="high" decoding="async"></figure>
{toc}
{inner}
{srcs}
{DISC}
</article>
{newsletter_form()}
{related}
</div>'''
    ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"][:110], "description": a["description"],
           "datePublished": a["published"], "dateModified": a["updated"], "image": img,
           "author": {"@type": "Organization", "name": AUTHOR, "url": SITE + "/about"},
           "publisher": {"@type": "Organization", "name": NAME, "url": SITE, "logo": {"@type": "ImageObject", "url": SITE + "/logo-512.png"}},
           "mainEntityOfPage": SITE + path},
          crumb_ld([("Home", "/"), ("Guides", "/guides"), (a["title"], path)])]
    write(path, head(seo_title(a), a["description"], path, "article", ld, image=img) + header("/guides") + body + FOOT, prio="0.8", lastmod=a["updated"])


for a in ARTS:
    build_article(a)

# pages
for p in PAGES:
    path = "/" + p["slug"]
    body = ext_rel(p["body"]).replace("{{NEWSLETTER_FORM}}", newsletter_form() if "{{NEWSLETTER_FORM}}" in p["body"] else "")
    if p.get("kind") == "tool":
        body += '\n<script src="/calc.js" defer></script>'
    ld = [crumb_ld([("Home", "/"), (p["title"], path)])]
    if p.get("kind") == "tool":
        ld.append({"@context": "https://schema.org", "@type": "WebApplication", "name": p["title"], "url": SITE + path, "applicationCategory": "FinanceApplication", "operatingSystem": "Any", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "description": p["description"]})
    if p["slug"] == "about":
        ld.append({"@context": "https://schema.org", "@type": "AboutPage", "name": "About " + NAME, "url": SITE + path})
    if p.get("kind") == "hub":
        ld.append({"@context": "https://schema.org", "@type": "CollectionPage", "name": p["title"], "url": SITE + path})
    write(path, head(p.get("seo_title") or p["title"] + " | " + NAME, p["description"], path, "website", ld) + header(p.get("nav") or None) + body + FOOT, prio=p.get("priority", "0.5"), lastmod=p.get("updated"))

# 404
write("/404", head("Page not found | " + NAME, "Page not found.", "/404", noindex=True) + header(None) + '<section><div class="wrap narrow"><h1>Page not found</h1><p>The page you are looking for does not exist or has moved. Try the <a href="/guides">guides</a> or go to the <a href="/">homepage</a>.</p></div></section>' + FOOT, fname="404.html", index=False)

# guides
g = '<section><div class="wrap"><h1>Beginner Investing &amp; Personal Finance Guides</h1><p>Plain-English guides on budgeting, saving, debt, and starting to invest. New to this? Begin with <a href="/how-to-start-investing-with-100-dollars">how to start investing with $100</a>, or try our <a href="/calculators">free calculators</a>.</p></div></section>'
for i, c in enumerate(CATS):
    g += f'<section class="{"soft" if i == 0 else ""}"><div class="wrap"><h2>{c}</h2><div class="grid">' + "".join(card(a) for a in ARTS if a["tag"] == c) + "</div></div></section>"
write("/guides", head("Beginner Investing & Personal Finance Guides | " + NAME, "Browse plain-English guides on budgeting, saving, paying off debt, and starting to invest, written for beginners.", "/guides", "website",
      [{"@context": "https://schema.org", "@type": "CollectionPage", "name": "Guides", "url": SITE + "/guides"}, crumb_ld([("Home", "/"), ("Guides", "/guides")])]) + header("/guides") + g + FOOT, prio="0.9")

# home
feat = [s for s in ["how-to-start-investing-with-100-dollars", "emergency-fund-before-investing", "budgeting-50-30-20-rule", "compound-interest-explained", "index-funds-vs-etfs", "debt-snowball-vs-avalanche"] if s in ARTBY]
latest = [a for a in ARTS if a["slug"] not in feat][:6]
home = f'''<div class="hero"><div class="wrap"><h1>Beginner investing and personal finance, explained simply.</h1><p>Practical guides to budgeting, saving, paying off debt and starting to invest, without hype or jargon.</p><a class="btn" href="/guides">Browse all guides</a> <a class="btn btn-light" href="/calculators">Free calculators</a></div></div>
<section><div class="wrap"><h2>Start here</h2><div class="grid">{"".join(card(ARTBY[s]) for s in feat)}</div></div></section>
<section class="soft"><div class="wrap"><h2>Latest guides</h2><div class="grid">{"".join(card(a) for a in latest)}</div><p style="margin-top:24px"><a href="/guides">See all guides &rarr;</a></p></div></section>
<section><div class="wrap"><h2>Free money calculators</h2><p>Plan your savings, pay off debt faster, estimate retirement savings and split your paycheck. <a href="/calculators">Try the calculators &rarr;</a></p></div></section>
{newsletter_form()}
<section class="soft"><div class="wrap narrow"><h2>Our approach</h2><p>We focus on budgeting, saving, debt payoff, low-cost diversified investing and long-term habits. No hype and no "get rich quick" promises. Everything here is educational. Read how we create and check our content in our <a href="/editorial-policy">editorial policy</a>.</p></div></section>'''
hld = [{"@context": "https://schema.org", "@graph": [
    {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": NAME, "description": "Beginner investing and personal finance guides", "inLanguage": "en-US", "publisher": {"@id": SITE + "/#org"}},
    {"@type": "Organization", "@id": SITE + "/#org", "name": NAME, "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/logo-512.png"}}]}]
write("/", head(NAME + " | Beginner Investing & Personal Finance", "Plain-English guides to budgeting, saving, paying off debt and starting to invest. Free calculators included. Built for beginners.", "/", "website", hld) + header("/") + home + FOOT, prio="1.0")

# ---------------------------------------------------------------- assets
for f in ["style.css", "favicon.svg", "logo-512.png", "og-image.png", "ads.txt", "calc.js"]:
    shutil.copy(os.path.join(AG, "assets", f), os.path.join(PUB, f))
shutil.copy(os.path.join(AG, "assets", "beginner-money-checklist.pdf"), os.path.join(PUB, "beginner-money-checklist.pdf"))
open(os.path.join(PUB, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
open(os.path.join(PUB, "_headers"), "w").write("/*\n  X-Content-Type-Options: nosniff\n  X-Frame-Options: SAMEORIGIN\n  Referrer-Policy: strict-origin-when-cross-origin\n  Permissions-Policy: camera=(), microphone=(), geolocation=()\n/style.css\n  Cache-Control: public, max-age=86400\n/calc.js\n  Cache-Control: public, max-age=86400\n/img/*\n  Cache-Control: public, max-age=604800\n/*.png\n  Cache-Control: public, max-age=604800\n/*.svg\n  Cache-Control: public, max-age=604800\n")
open(os.path.join(PUB, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{p}</loc><lastmod>{lm}</lastmod><priority>{pr}</priority></url>\n" for p, pr, lm in sorted(SITEMAP, key=lambda x: -float(x[1]))) + "</urlset>\n")
print(f"built {len(ARTS)} articles, {len(PAGES)} pages, {len(SITEMAP)} sitemap urls -> public/")
