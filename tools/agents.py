#!/usr/bin/env python3
"""DealPulse agent fleet. Rule-based by default; LLM polish only if DEALPULSE_LLM_KEY set.
Guardrails: never invent prices, always credit source, label sponsored, drafts only for social/email."""
import json, os, re, sys, urllib.request, collections, datetime, pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def load():
    d=json.loads((ROOT/"data/deals.json").read_text()); return d
def llm(prompt):
    key=os.environ.get("DEALPULSE_LLM_KEY")
    if not key: return None
    try:
        req=urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key="+key,
          data=json.dumps({"contents":[{"parts":[{"text":prompt}]}]}).encode(),headers={"Content-Type":"application/json"})
        r=json.loads(urllib.request.urlopen(req,timeout=30).read())
        return r["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e: return None
def top(deals,n=10): return sorted(deals,key=lambda d:-d.get("score",0))[:n]
def verifier(d):
    flags=[]
    for x in d["deals"]:
        if not x.get("price"): flags.append((x["id"],"no-price"))
        if re.search(r"\b(free|\$0)\b",x["title"],re.I) and (x.get("price") or 0)>0: flags.append((x["id"],"free-claim-mismatch"))
        if x.get("score",0)>95: flags.append((x["id"],"score-too-high"))
    return flags
def roundup(d):
    lines=["# Today's best deals (AI roundup, source-credited)"]
    for x in top(d["deals"],10):
        lines.append(f"- **{x['title']}** — ${x['price']} at {x['store']} (score {x['score']}, via {x['source']}) {x['link']}")
    return "\n".join(lines)
def seo(d):
    cats=collections.Counter(x["category"] for x in d["deals"])
    out={}
    for c,n in cats.items():
        items=top([x for x in d["deals"] if x["category"]==c],5)
        out[c]=f"# Best {c} deals today\n{n} live deals, AI-scored hourly.\n" + "\n".join(f"- {x['title']} — ${x['price']} ({x['store']}, via {x['source']})" for x in items)
    return out
def social(d):
    return [f"🔥 Deal Score {x['score']}: {x['title']} — ${x['price']} at {x['store']} (via {x['source']}) {x['link']} #deals" for x in top(d["deals"],5)]
def newsletter(d): return "Subject: Today's top DealPulse scores\n\n"+roundup(d)+"\n\nPrices checked at source time; can change."
def analytics(d):
    cats=collections.Counter(x["category"] for x in d["deals"]); stores=collections.Counter(x["store"] for x in d["deals"])
    return {"count":len(d["deals"]),"categories":dict(cats),"top_stores":stores.most_common(5),
            "avg_score":round(sum(x.get("score",0) for x in d["deals"])/max(1,len(d["deals"])),1),
            "hot":sum(1 for x in d["deals"] if x.get("score",0)>=75)}
def health(d):
    return {"deals":len(d["deals"]),"generated_at":d.get("generated_at"),"verifier_flags":len(verifier(d)),
            "missing_links":sum(1 for x in d["deals"] if not x.get("link"))}
def coverage(d):
    from taxonomy import TAXONOMY, NAMED
    cats=collections.Counter(x["category"] for x in d["deals"])
    rows={name:cats.get(name,0) for name,*_ in TAXONOMY}
    thin=[c for c,n in rows.items() if n<5]
    return {"named":{c:rows.get(c,0) for c in NAMED},"all":rows,"thin_or_empty":thin,
            "hunt_priority_next_run":sorted(rows,key=lambda c:rows[c])}
def strategy(d):
    a=analytics(d); return (f"# Weekly strategy\nDeals live: {a['count']}; hot: {a['hot']}; avg score {a['avg_score']}.\n"
      f"Top categories: {a['categories']}. Grow: SEO roundups, alerts, social drafts. Monetize: affiliate, then ads at traffic. "
      "Human approval required for: spending, ad deals, social posting, email sending.")
AGENTS={"verifier":lambda d:json.dumps(verifier(d)),"roundup":roundup,"seo":lambda d:json.dumps(seo(d),indent=1),
"social":lambda d:"\n".join(social(d)),"newsletter":newsletter,"analytics":lambda d:json.dumps(analytics(d),indent=1),
"health":lambda d:json.dumps(health(d),indent=1),"strategy":strategy,
"coverage":lambda d:json.dumps(coverage(d),indent=1)}
if __name__=="__main__":
    d=load(); name=sys.argv[1] if len(sys.argv)>1 else "health"
    out=AGENTS[name](d)
    dest=ROOT/"data"/"agents"; dest.mkdir(exist_ok=True)
    (dest/(name+".md")).write_text(out if isinstance(out,str) else str(out))
    print(out[:2000])
