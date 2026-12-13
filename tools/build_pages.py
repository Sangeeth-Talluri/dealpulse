#!/usr/bin/env python3
"""Generate SEO store/category/local pages from data/deals.json (static, fast).
Every taxonomy category gets a page — live deals, subcategories, top stores and
an agent-written buying guide — even when momentarily empty (honest empty state,
hourly hunt scheduled)."""
import json,re,html
from pathlib import Path
from collections import defaultdict
from taxonomy import TAXONOMY, slug
base=Path(__file__).parent.parent
d=json.loads((base/"data/deals.json").read_text()); deals=d["deals"]
CSS="body{font-family:system-ui;margin:0;background:#f7f8f7;color:#14201a}main{max-width:1080px;margin:auto;padding:20px 16px}a{color:#047857}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}.card{background:#fff;border:1px solid #e3e9e5;border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:8px}.score{align-self:flex-start;background:#ecfdf5;color:#047857;font-weight:800;border-radius:999px;padding:3px 10px;font-size:13px}.price{font-size:22px;font-weight:800;color:#047857}.btn{background:#059669;color:#fff;text-decoration:none;font-weight:700;padding:10px 16px;border-radius:10px}.row{display:flex;justify-content:space-between;align-items:center;margin-top:auto}.small{font-size:12px;color:#5c6b62}.chips{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.chip{background:#fff;border:1px solid #e3e9e5;border-radius:999px;padding:6px 12px;font-size:13px;font-weight:600}.guide{background:#ecfdf5;border-radius:16px;padding:16px;margin:14px 0}select{padding:9px;border-radius:10px;border:1px solid #e3e9e5;margin:0 8px 12px 0}"
FILTER_JS="""<script>
function filt(){var s=document.getElementById('fs').value,p=parseFloat(document.getElementById('fp').value||'1e9');
document.querySelectorAll('.card').forEach(function(c){var ok=(!s||c.dataset.store==s)&&(parseFloat(c.dataset.price||'1e9')<=p);c.style.display=ok?'':'none'})}
</script>"""
def cards(items):
    return "".join(f'<article class="card" data-store="{html.escape(x["store"])}" data-price="{x["price"] or 999999}"><span class="score">Deal Score {x["score"]}</span><h3>{html.escape(x["title"])}</h3><div class="small">{html.escape(x["store"])} · {html.escape(x["category"])} · via {html.escape(x["source"])}</div><div class="row"><span class="price">{"$"+format(x["price"],",.2f") if x["price"] else "See price"}</span><a class="btn" rel="nofollow sponsored noopener" target="_blank" href="{html.escape(x["link"])}">Get deal</a></div></article>' for x in items[:60])
def page(title,items,desc,extra="",empty="No live deals right now — the AI hunt runs hourly, check back soon."):
    stores=sorted({x["store"] for x in items})
    filt=""
    if items:
        filt='<div><select id="fs" onchange="filt()"><option value="">All stores</option>'+"".join(f'<option>{html.escape(s)}</option>' for s in stores)+'</select><select id="fp" onchange="filt()"><option value="1e9">Any price</option><option value="25">Under $25</option><option value="50">Under $50</option><option value="100">Under $100</option><option value="500">Under $500</option><option value="1000">Under $1,000</option></select></div>'
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} — DealPulse</title><meta name="description" content="{html.escape(desc)}"><meta property="og:title" content="{html.escape(title)} — DealPulse"><meta property="og:description" content="{html.escape(desc)}"><style>{CSS}</style></head><body><main><p><a href="../index.html">← DealPulse home</a> · <a href="index.html">All categories</a> · <a href="../stores/index.html">Stores</a></p><h1>{html.escape(title)}</h1><p>{html.escape(desc)} Updated hourly by AI. Prices can change; sponsored links labeled in footer disclosure.</p>{extra}{filt}<div class="grid">{cards(items) or f"<p>{empty}</p>"}</div><footer><small>DealPulse may earn affiliate commission at no cost to you. Sources credited on every card.</small></footer></main>{FILTER_JS}</body></html>'''
# --- Category pages: full taxonomy, always present ---
for stale in (base/"categories").glob("*.html"): stale.unlink()
for stale in (base/"stores").glob("*.html"): stale.unlink()
by_cat=defaultdict(list)
for x in deals: by_cat[x["category"]].append(x)
out=base/"categories"; out.mkdir(exist_ok=True); links=[]
for name,_k,subs,stores,guide,_q in TAXONOMY:
    items=sorted(by_cat.get(name,[]),key=lambda x:-x["score"])
    extra=('<div class="chips">'+"".join(f'<span class="chip">{html.escape(s)}</span>' for s in subs)+'</div>'
           f'<div class="guide"><b>How to buy {html.escape(name.lower())} for less</b><p>{html.escape(guide)}</p>'
           f'<p class="small">Top stores hunted: {html.escape(", ".join(stores))}.</p></div>')
    (out/f"{slug(name)}.html").write_text(page(
        f"{name} deals today",items,
        f"Best {name.lower()} deals in the USA — {len(items)} live, AI-scored, refreshed hourly. Subcategories: {', '.join(subs)}.",
        extra=extra,
        empty=f"No live {name.lower()} deals this hour — the targeted AI hunt for {name.lower()} runs every hour and this page fills automatically."))
    links.append(f'<li><a href="{slug(name)}.html">{html.escape(name)} deals</a> ({len(items)})</li>')
# leftover categories present in data but not taxonomy (e.g. More Deals)
for name,items in sorted(by_cat.items()):
    if name in {t[0] for t in TAXONOMY}: continue
    (out/f"{slug(name)}.html").write_text(page(f"{name} deals today",items,f"Best {name} deals in the USA, AI-scored and refreshed hourly."))
    links.append(f'<li><a href="{slug(name)}.html">{html.escape(name)} deals</a> ({len(items)})</li>')
(out/"index.html").write_text(page("All deal categories",[],"Every DealPulse category — laptops, phones, printers, electronics, air products, accessories, clothes, TVs, refrigerators, washers & dryers and more, hunted hourly across US stores.").replace('<div class="grid">','<ul>'+"".join(links)+'</ul><div class="grid">'))
# --- Store pages ---
groups=defaultdict(list)
for x in deals: groups[x["store"]].append(x)
out=base/"stores"; out.mkdir(exist_ok=True); links=[]
for name,items in sorted(groups.items()):
    if name=="See deal": continue
    (out/f"{slug(name)}.html").write_text(page(f"{name} deals today",items,f"Best {name} deals in the USA, AI-scored and refreshed hourly."))
    links.append(f'<li><a href="{slug(name)}.html">{html.escape(name)} deals</a> ({len(items)})</li>')
(out/"index.html").write_text(page("All stores",[],"Browse DealPulse deals by store.").replace('<div class="grid">','<ul>'+"".join(links)+'</ul><div class="grid">'))
# --- Local pages ---
metros=["Atlanta","New York","Los Angeles","Chicago","Houston","Dallas","Miami","Seattle","Denver","Phoenix","Boston","Nashville","Charlotte","Austin","Portland"]
out=base/"local"; out.mkdir(exist_ok=True); links=[]
local=[x for x in deals if x["category"] in ("Local & Food","Grocery")]
for m in metros:
    (out/f"{slug(m)}.html").write_text(page(f"Deals in {m}",local+deals[:20],f"Local food, grocery and national online deals for {m} shoppers. National deals ship or pickup locally where the retailer offers it."))
    links.append(f'<li><a href="{slug(m)}.html">Deals in {m}</a></li>')
(out/"index.html").write_text(page("Local deals by city",[],"DealPulse local deal pages for major US metros.").replace('<div class="grid">','<ul>'+"".join(links)+'</ul><div class="grid">'))
print("pages built", len(list(base.glob('stores/*.html'))), len(list(base.glob('categories/*.html'))), len(list(base.glob('local/*.html'))))
