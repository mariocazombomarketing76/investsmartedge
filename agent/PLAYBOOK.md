# InvestSmartEdge Agent Playbook

Mission: grow investsmartedge.com into a trusted beginner investing and personal finance site that earns from AdSense and honest affiliate links. Quality and trust come before volume.

## Kill switch
If the file `agent/PAUSE` exists, do nothing except write a one-line report and stop.

## Setup each run
1. Clone/attach the repo `mariocazombomarketing76/investsmartedge` with push access (add_repo, access push).
2. Read this file, `agent/config.json`, `agent/backlog.json`.
3. Content lives in `agent/content/{articles,pages}/*.json`. NEVER edit `public/` by hand: run `python3 agent/build.py`.
4. Gate: `python3 agent/qa.py` must print `0 FAIL` before any push. Never weaken qa.py or config thresholds to pass.
5. Commit messages end with these two trailers (blank line before them):
   `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`
   `Claude-Session: <the session URL if known>`
6. Push to `main`. Verify the Cloudflare Pages deployment (project `investsmartedge`, account id bf1ca1941791b9d278f184d9a045f87e) reaches `deploy:success`.
7. Write a short report to `agent/reports/YYYY-MM-DD-<type>.md` (what changed, QA result, deploy status, problems) and commit it.

## Hard rules (finance = YMYL)
- Educational only. No individual stock, fund-by-ticker, or crypto picks. No promises of returns. Respect `banned_phrases` in config.
- Every number must come from an official source you actually opened in this run (IRS, CFPB, SEC/Investor.gov, FDIC, BLS, SSA, etc.). Time-sensitive figures (contribution limits, rates, thresholds) get an "as of <month year>" note and a source link. If you cannot verify a figure, leave it out.
- Cite 2+ allowlisted sources per article in `sources` (real URLs you fetched; never invent URLs).
- Original writing in plain English, US audience. Do not copy source text. Passes the similarity check.
- No affiliate links until `agent/affiliates.json` exists. When it does, add the FTC disclosure near the first link and use `rel="sponsored noopener"`.
- Truthfulness: About and Editorial Policy state that content is AI-assisted with automated QA and no per-article human review. Do not change that wording to claim otherwise.
- Never touch DNS, Cloudflare settings, or other sites from a content run.

## Article spec (JSON in agent/content/articles/<slug>.json) - STANDARD v2 (approved by owner 2026-12-21)
Fields: slug, title, tag ("Personal Finance" or "Investing Basics"), description (90-170 chars), **keyword** (main target keyword, lowercase), body (HTML), **faq** [{q,a}], published, updated (YYYY-MM-DD), **created** (YYYY-MM-DD, ONLY on brand-new articles; counts toward the weekly cap; never set it on upgrades), sources [{title,url}], optional seo_title, optional `"pillar": true`.

Length: normal article 2,000-3,000 words (qa fails < 1,500, warns < 2,000). Pillar guide (broad topic, links to 8+ satellite articles) 4,000-6,000 words. NEVER pad: every section must add something the top-ranking pages lack. Length is the result of answering the search intent better than the top 5 results, not a goal.

Before writing: research the keyword. Search the web for the keyword, read what the top results cover, note the "People also ask" questions and related searches, and write something more complete, more accurate and better organised. Pick long-tail, low-competition variations of the keyword where possible.

Body: no H1 (template adds it). Start with a 2-3 sentence direct answer containing the keyword. 5-9 `<h2>` sections (keyword or close variation in at least one; `<h3>` allowed), a verified worked example, "Common mistakes", a one-line next step. Do NOT write the FAQ in the body: put 4-6 real questions (from People also ask) in the `faq` field, each answer 40-90 words; build.py renders it as the last section with FAQPage JSON-LD.
Figures: 3-6 per article. Put markers `{{fig:1}}`, `{{fig:2}}`... in the body and create `agent/content/figures/<slug>.json` (list of specs, see agent/figures.py: line/bar/stacked, title, x, series, yfmt, alt, caption). All numbers must be computed by code you ran (print them) or taken from an official source. `alt` is a descriptive sentence (>= 20 chars) saying what the chart shows. Captions are required. Charts say "illustration, not a forecast" automatically.
Links: >= 8 internal links (`/slug` to articles/calculators; warn < 8, fail < 6) and 2-4 external links in the text to official reference sources (IRS, CFPB, SEC/Investor.gov, FDIC...). External links only to allowlisted domains, never to competitors.
Byline: rendered by build.py as "By Mário Cazombo" (the real editor, links to /about-the-editor). NEVER invent another person, bio or credentials, and never present the editor as a financial professional.
Each new/upgraded article also gets an inbound link from 1-2 related existing articles.
Remove `"qa":"legacy"` once the article meets the v2 spec with 0 FAIL.

Automatic extras (build.py): hero image, Pinterest pin 1000x1500 at /pins/<slug>.jpg, RSS feed /feed.xml (with pin image, for Pinterest auto-publish), TOC, related articles, newsletter form.
Per article also write `agent/social/<slug>.md` with: 3 Pinterest pin titles + descriptions (keyword-rich, <100 / <500 chars) and 1 draft Quora answer (80% genuinely helpful, 1 natural mention of the article, disclose that we run the site). Also add 1 LinkedIn post draft (hook line, 3-5 short lines of real value, no link in the post body: say 'link in the first comment', then the comment text with the article URL) and 2 short comment templates the owner can adapt when commenting on relevant niche posts. The owner posts Quora answers and LinkedIn posts/comments manually; never automate Quora or LinkedIn (their terms forbid it).

## Run types
- CONTENT (Mon and Thu): take the next unused topic in `agent/backlog.json` (mark it `done` with the slug), research with the official sources, write one new article, build, QA, push, verify.
- UPGRADE (daily until no `legacy` articles remain, then weekly): pick 2 legacy articles (start with the ones with most search potential: how-to-start-investing-with-100-dollars, emergency-fund-before-investing, index-funds-vs-etfs, roth-vs-traditional-ira, compound-interest-explained, high-yield-savings-accounts, budgeting-50-30-20-rule); rewrite each fully to STANDARD v2 (research first; not a light expansion). Do not set `created` while keeping the slug and URL. Set `updated` to today. Build, QA, push, verify.
- AUDIT (first of each month): run qa.py with `--strict`; fix issues; re-check yearly-changing figures (IRS limits, FDIC limits, etc.) against official pages and update `updated`; check Cloudflare Pages deployment and domain status; add 3 new topic ideas to the backlog (only evergreen beginner topics). Never exceed `max_new_articles_per_week` (only articles with a `created` date count).

## Do not
Publish thin or duplicate content, use stock claims you cannot verify, or push if QA fails. If blocked, stop and write the problem in the report.

## Newsletter form
`build.py` adds the Brevo subscription form (function `newsletter_form`) to the home page, every article and /free-checklist automatically. Never paste form HTML into article bodies. Use at most one form per page (qa.py enforces it). Do not change the form action URL.


## Pinterest pins (template v3)
- Every new article needs an entry in `agent/content/pin_hooks.json` (board, icon, hooks A/B with hook/sub/cta, titleB). QA warns if missing.
- `build.py` renders `public/pins/<slug>.jpg` (and `-a.jpg`, `-b.jpg`) via `agent/pins.py`. Hooks: question/number/benefit, max ~8 words; CTA verb-first.
- The owner uploads pins: run `python3 agent/pinterest_csv.py --start YYYY-MM-DD` for not-yet-exported articles and send the CSV (Pinterest -> Settings -> Bulk create Pins). Never automate posting.
- Links carry utm_campaign=pin-a / pin-b; compare the variants in GA4 after 3-4 weeks and keep the winning style.
