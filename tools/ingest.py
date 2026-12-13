#!/usr/bin/env python3
"""DealPulse AI hunt pipeline: public RSS -> dedupe/categorize/score/expire -> data/deals.json
General feeds + targeted category hunts (public keyword RSS) so every taxonomy
category — laptops, phones, printers, TVs, fridges, washers/dryers, air
products, accessories, clothes, electronics — always has live entries.
Thin/empty categories are hunted FIRST each run (priority from last run's counts).
Sources are public RSS feeds published for syndication. Each deal keeps source +
checked time + original link. Never invent prices: parsed from title only, else null."""
import urllib.request, urllib.parse, xml.etree.ElementTree as ET, re, json, hashlib, html, collections
from datetime import datetime, timezone, timedelta
from pathlib import Path
from taxonomy import TAXONOMY, CATS, categorize, NAMED
FEEDS=[("Slickdeals Frontpage","https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1"),
("BensBargains","https://bensbargains.com/rss/"),
("Dealcatcher","https://www.dealcatcher.com/rss/"),
("Hip2Save","https://hip2save.com/feed/"),
("RetailMeNot","https://www.retailmenot.com/blog/feed"),
("FreebieShark","https://freebieshark.com/feed/"),
("Spoofee","https://www.spoofee.com/rss.php")]
# Targeted hunts: one public keyword-RSS per taxonomy category with a hunt query.
TARGETED=[(name, q) for name, _k, _s, _st, _g, q in TAXONOMY if q]
def hunt_url(q):
    return "https://slickdeals.net/newsearch.php?q="+urllib.parse.quote(q)+"&searcharea=deals&searchin=first&rss=1"
STORES=["amazon","walmart","target","best buy","costco","newegg","ebay","home depot","lowe's","nike","adidas","dell","lenovo","hp","samsung","lg","apple","macy's","kohl's","chewy","wayfair","ikea","gamestop","staples","office depot","sams club","bj's","aldi","cvs","walgreens","dollar general","five below","nordstrom","gap","old navy","sephora","ulta","petco","petsmart","autozone","harbor freight","ace hardware","menards","micro center","woot","groupon","expedia","southwest","delta","starbucks","mcdonald's","dunkin","chipotle","domino's","kroger","publix","whole foods","instacart","doordash","grubhub","aj madison","brandsmart usa","p.c. richard","conn's","anker","brother","canon","epson","ge appliances","whirlpool","maytag","frigidaire","kitchenaid","dyson","shark","ninja","b&h","adorama","antonline","woot!"]
def clean(s): return html.unescape(re.sub(r"<[^>]+>"," ",s or "")).strip()
def price(t):
    m=re.search(r"\$\s?([\d,]+(?:\.\d{2})?)",t); return float(m.group(1).replace(",","")) if m else None
def discount(t):
    m=re.search(r"(\d{1,3})%\s*off",t.lower()); return int(m.group(1)) if m and int(m.group(1))<=100 else None
def coupon(t):
    m=re.search(r"(?:code|promo|coupon)\s*[:\-]?\s*([A-Z0-9]{5,16})\b",t)
    return m.group(1) if m else None
def store(t):
    low=t.lower()
    for s in STORES:
        if s in low: return s.title()
    return "See deal"
def score(title,p,age_h):
    s=50; low=title.lower()
    if any(w in low for w in ["free","bogo","clearance","price mistake","lowest","all-time low","record low"]): s+=20
    m=re.search(r"(\d{2})%\s*off",low)
    if m: s+=min(25,int(m.group(1))//2)
    if p and p<25: s+=8
    if p and p>500: s+=5
    s-=min(20,int(age_h)//6)
    return max(5,min(99,s))
def fetch(name,url,max_age_h=96,limit=100,force_category=None):
    req=urllib.request.Request(url,headers={"User-Agent":"DealPulseBot/1.0 (+https://github.com/Sangeeth-Talluri/dealpulse)"})
    root=ET.fromstring(urllib.request.urlopen(req,timeout=25).read())
    out=[]
    for it in root.iter("item"):
        if len(out)>=limit: break
        title=clean(it.findtext("title")); link=(it.findtext("link") or "").strip()
        if not title or not link: continue
        desc=clean(it.findtext("description"))[:280]
        pub=it.findtext("pubDate") or ""
        try: dt=datetime.strptime(pub,"%a, %d %b %Y %H:%M:%S %z")
        except Exception: dt=datetime.now(timezone.utc)
        age=(datetime.now(timezone.utc)-dt).total_seconds()/3600
        if age>max_age_h: continue
        p=price(title)
        cat=categorize(title,desc)
        if cat=="More Deals" and force_category: cat=force_category
        out.append({"id":hashlib.sha1(link.encode()).hexdigest()[:12],"title":title,"link":link,"description":desc,
        "price":p,"discount_pct":discount(title+" "+desc),"coupon_code":coupon(title+" "+desc),"category":cat,"store":store(title+" "+desc),"source":name,
        "published":dt.isoformat(),"checked_at":datetime.now(timezone.utc).isoformat(),
        "expires_at":(dt+timedelta(hours=max(72,max_age_h))).isoformat(),"score":score(title,p,age)})
    return out
def hunt_order(base):
    """Thin categories first: order targeted hunts by last run's live counts."""
    prev={}
    try:
        old=json.loads((base/"data/deals.json").read_text())
        prev=collections.Counter(d["category"] for d in old["deals"])
    except Exception: pass
    return sorted(TARGETED,key=lambda t:prev.get(t[0],0)), prev
def main():
    base=Path(__file__).parent.parent
    deals,seen,counts=[],[],{}
    def add(got):
        n=0
        for d in got:
            key=re.sub(r"[^a-z0-9]","",d["title"].lower())[:70]
            if key in seen: continue
            seen.append(key); deals.append(d); n+=1
        return n
    for name,url in FEEDS:
        try:
            got=fetch(name,url); counts[name]=add(got); print(name,counts[name])
        except Exception as e: counts[name]=0; print(name,"ERR",e)
    # Targeted category hunts, thinnest first; sparse appliance categories get a
    # 7-day window (honestly timestamped) so they never sit empty.
    order,prev=hunt_order(base)
    print("hunt priority (thin first):",[t[0] for t in order])
    for cat,q in order:
        name=f"Slickdeals search: {cat}"
        try:
            got=fetch(name,hunt_url(q),max_age_h=168,limit=20,force_category=cat)
            counts[name]=add(got); print(name,counts[name])
        except Exception as e: counts[name]=0; print(name,"ERR",e)
    deals.sort(key=lambda d:-d["score"])
    cat_counts=dict(collections.Counter(d["category"] for d in deals))
    out={"generated_at":datetime.now(timezone.utc).isoformat(),"count":len(deals),
         "sources":counts,"category_counts":cat_counts,
         "named_category_counts":{c:cat_counts.get(c,0) for c in NAMED},"deals":deals}
    (base/"data/deals.json").write_text(json.dumps(out,indent=1))
    hp=base/"data/price-history.json"
    hist=json.loads(hp.read_text()) if hp.exists() else {}
    now=datetime.now(timezone.utc).isoformat()
    for d in deals:
        if d["price"]:
            rows=hist.setdefault(d["id"],{"title":d["title"][:90],"points":[]})
            if not rows["points"] or rows["points"][-1]["price"]!=d["price"]:
                rows["points"].append({"at":now,"price":d["price"]})
            rows["points"]=rows["points"][-60:]
    hp.write_text(json.dumps(hist,indent=1))
    print("total",len(deals)); print("named:",out["named_category_counts"])
if __name__=="__main__": main()
