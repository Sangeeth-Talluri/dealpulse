# DealPulse agent fleet — no-human operations
| Agent | Schedule | Output | Guardrail |
|---|---|---|---|
| Hunter (ingest.py) | hourly :07 | data/deals.json | source-credited, prices from source only |
| Verifier | hourly | data/agents/verifier.md | flags fake/free mismatch, no-price |
| Health/self-healing | hourly | health.md | broken-link/feed counts |
| Roundup + SEO | daily 13:03 UTC | roundup.md, seo.md | no invented prices |
| Social drafts | daily | social.md | DRAFTS only, human posts |
| Newsletter digest | daily | newsletter.md | DRAFT only, human sends |
| Analytics | daily | analytics.md | counts only |
| Strategy | weekly Mon | strategy.md | human approves money/ads |
LLM polish optional via DEALPULSE_LLM_KEY secret; rule-based fallback always works.
Human approval only for: domain/ads spending, social posting, email sending, affiliate contracts.
