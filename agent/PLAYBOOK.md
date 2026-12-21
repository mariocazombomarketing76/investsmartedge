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

## Article spec (JSON in agent/content/articles/<slug>.json)
Fields: slug, title, tag ("Personal Finance" or "Investing Basics"), description (90-170 chars), body (HTML), published, updated (YYYY-MM-DD), sources [{title,url}], optional seo_title.
Body: no H1 (the template adds it). Start with a 2-3 sentence answer. 5-8 `<h2>` sections (`<h3>` allowed), 1,200-1,800 words, a short worked example with simple math you have verified by running it, a "Common mistakes" section, a short FAQ-style closing section, and a one-line "next step". Add 4+ internal links (`/slug` paths to existing articles/calculators) and relevant calculator links (/compound-interest-calculator, /savings-goal-calculator, /debt-payoff-calculator, /retirement-calculator, /budget-calculator). Remove `"qa":"legacy"` once an article passes without warnings.
Also add 1-2 inbound links to each new article from existing related articles.

## Run types
- CONTENT (Mon and Thu): take the next unused topic in `agent/backlog.json` (mark it `done` with the slug), research with the official sources, write one new article, build, QA, push, verify.
- UPGRADE (daily until no `legacy` articles remain, then weekly): pick the 3 thinnest articles with `"qa":"legacy"`; rewrite and expand each to meet the spec while keeping the slug and URL. Set `updated` to today. Build, QA, push, verify.
- AUDIT (first of each month): run qa.py with `--strict`; fix issues; re-check yearly-changing figures (IRS limits, FDIC limits, etc.) against official pages and update `updated`; check Cloudflare Pages deployment and domain status; add 3 new topic ideas to the backlog (only evergreen beginner topics). Never exceed `max_new_articles_per_week`.

## Do not
Publish thin or duplicate content, use stock claims you cannot verify, or push if QA fails. If blocked, stop and write the problem in the report.

## Newsletter form
`build.py` adds the Brevo subscription form (function `newsletter_form`) to the home page, every article and /free-checklist automatically. Never paste form HTML into article bodies. Use at most one form per page (qa.py enforces it). Do not change the form action URL.
