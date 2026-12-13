#!/usr/bin/env python3
"""Generate SEO store/category/local pages from data/deals.json (static, fast)."""
import json,re,html
from pathlib import Path
from collections import defaultdict
base=Path(__file__).parent.parent
d=json.loads((base/"data/deals.json").read_text()); deals=d["deals"]
def slug(s): return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")
def page(title,items,desc):
    cards="".join(f'<article class="card"><span class="score">Deal Score {x["score"]}</span><h3>{html.escape(x["title"])}</h3><div class="small">{html.escape(x["store"])} · {html.escape(x["category"])} · via {html.escape(x["source"])}</div><div class="row"><span class="price">{"$"+format(x["price"],",.2f") if x["price"] else "See price"}</span><a class="btn" rel="nofollow sponsored noopener" target="_blank" href="{html.escape(x["link"])}">Get deal</a></div></article>' for x in items[:60])
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)} — DealPulse</title><meta name="description" content="{html.escape(desc)}"><style>body{{font-family:system-ui;margin:0;background:#f7f8f7;color:#14201a}}main{{max-width:1080px;margin:auto;padding:20px 16px}}a{{color:#047857}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}}.card{{background:#fff;border:1px solid #e3e9e5;border-radius:16px;padding:16px;display:flex;flex-direction:column;gap:8px}}.score{{align-self:flex-start;background:#ecfdf5;color:#047857;font-weight:800;border-radius:999px;padding:3px 10px;font-size:13px}}.price{{font-size:22px;font-weight:800;color:#047857}}.btn{{background:#059669;color:#fff;text-decoration:none;font-weight:700;padding:10px 16px;border-radius:10px}}.row{{display:flex;justify-content:space-between;align-items:center;margin-top:auto}}.small{{font-size:12px;color:#5c6b62}}</style></head><body><main><p><a href="../index.html">← DealPulse home</a></p><h1>{html.escape(title)}</h1><p>{html.escape(desc)} Updated hourly by AI. Prices can change; sponsored links labeled in footer disclosure.</p><div class="grid">{cards or "<p>No live deals right now — check back in an hour.</p>"}</div><footer><small>DealPulse may earn affiliate commission at no cost to you. Sources credited on every card.</small></footer></main></body></html>'''
for kind,key in (("stores","store"),("categories","category")):
    groups=defaultdict(list)
    for x in deals: groups[x[key]].append(x)
    out=base/kind; out.mkdir(exist_ok=True)
    links=[]
    for name,items in sorted(groups.items()):
        if name=="See deal": continue
        (out/f"{slug(name)}.html").write_text(page(f"{name} deals today",items,f"Best {name} deals in the USA, AI-scored and refreshed hourly."))
        links.append(f'<li><a href="{slug(name)}.html">{html.escape(name)} deals</a> ({len(items)})</li>')
    (out/"index.html").write_text(page(f"All {kind}",[],f"Browse DealPulse deals by {kind}.").replace('<div class="grid">','<ul>'+"".join(links)+'</ul><div class="grid">'))
# local pages: top US metros, local/food + national deals usable anywhere, honest labeling
metros=["Atlanta","New York","Los Angeles","Chicago","Houston","Dallas","Miami","Seattle","Denver","Phoenix","Boston","Nashville","Charlotte","Austin","Portland"]
out=base/"local"; out.mkdir(exist_ok=True); links=[]
local=[x for x in deals if x["category"] in ("Local & Food","Grocery")]
for m in metros:
    (out/f"{slug(m)}.html").write_text(page(f"Deals in {m}",local+deals[:20],f"Local food, grocery and national online deals for {m} shoppers. National deals ship or pickup locally where the retailer offers it."))
    links.append(f'<li><a href="{slug(m)}.html">Deals in {m}</a></li>')
(out/"index.html").write_text(page("Local deals by city",[],"DealPulse local deal pages for major US metros.").replace('<div class="grid">','<ul>'+"".join(links)+'</ul><div class="grid">'))
print("pages built", len(list(base.glob('stores/*.html'))), len(list(base.glob('categories/*.html'))), len(list(base.glob('local/*.html'))))
