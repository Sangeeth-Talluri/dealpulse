# DealPulse — AI-hunted deals, verified hourly
**Live:** https://dealpulse-ten.vercel.app (update after deploy)
Slickdeals alternative: clean, fast, mobile-first. AI pipeline hunts public deal feeds 24/7, dedupes, categorizes, scores every deal, auto-expires stale ones. No clutter, no fake discounts — every card credits its source and checked time.
## Run pipeline
`python3 tools/ingest.py` → `data/deals.json`. Schedule hourly (cron/GitHub Actions/Vercel Cron) + redeploy, or serve deals.json from storage.
## Monetization
Affiliate links (rel=sponsored), labeled sponsored deals, display ad slots (ads.txt placeholder), email alerts list. See docs/MONETIZATION.md.
## Roadmap
Price-history honesty (real vs inflated MSRP), personalization, instant alerts, community votes, native app.
