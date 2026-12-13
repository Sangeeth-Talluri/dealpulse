#!/usr/bin/env python3
"""DealPulse AI hunt pipeline: public RSS -> dedupe/categorize/score/expire -> data/deals.json
Sources are public RSS feeds published for syndication. Each deal keeps source + checked time + original link.
Never invent prices: price parsed from title only, else null."""
import urllib.request, xml.etree.ElementTree as ET, re, json, hashlib, html
from datetime import datetime, timezone, timedelta
from pathlib import Path
FEEDS=[("Slickdeals Frontpage","https://slickdeals.net/newsearch.php?mode=frontpage&searcharea=deals&searchin=first&rss=1"),
("BensBargains","https://bensbargains.com/rss/"),
("Dealcatcher","https://www.dealcatcher.com/rss/"),
("Hip2Save","https://hip2save.com/feed/"),
("RetailMeNot","https://www.retailmenot.com/blog/feed"),
("FreebieShark","https://freebieshark.com/feed/"),
("Spoofee","https://www.spoofee.com/rss.php")]
CATS={"Tech":["laptop","monitor","headphone","earbud","tv","phone","tablet","ssd","gpu","keyboard","mouse","speaker","watch","camera","router","usb","charger","airpods","iphone","samsung","lg oled","computer"],
"Gaming":["xbox","playstation","ps5","nintendo","game","steam","controller"],
"Home":["vacuum","kitchen","air fryer","mattress","furniture","lamp","cookware","coffee","tool","drill","patio","grill"],
"Grocery":["grocery","coffee beans","snack","protein","vitamin","supplement","food"],
"Fashion":["shoes","sneaker","jacket","shirt","dress","nike","adidas","clothing","sunglasses"],
"Travel":["flight","hotel","airline","vacation","cruise","luggage"],
"Kids":["lego","toy","kids","baby","stroller"],
"Beauty":["skincare","shampoo","toothbrush","razor","beauty","perfume","makeup","serum","sunscreen"],
"Tools & DIY":["drill","tool set","wrench","pressure washer","leaf blower","dewalt","milwaukee","ryobi","ladder"],
"Pets":["dog food","cat food","pet","chewy","litter","aquarium"],
"Auto":["tire","dash cam","motor oil","jump starter","car wash","auto parts"],
"Local & Food":["restaurant","pizza","burger","doordash","grubhub","takeout"],
"Gift Cards":["gift card","egift","giftcard"],
"Health":["fitness","yoga","dumbbell","treadmill","massage","thermometer"]}
STORES=["amazon","walmart","target","best buy","costco","newegg","ebay","home depot","lowe's","nike","adidas","dell","lenovo","hp","samsung","lg","apple","macy's","kohl's","chewy","wayfair","ikea","gamestop","staples","office depot","sams club","bj's","aldi","cvs","walgreens","dollar general","five below","nordstrom","gap","old navy","sephora","ulta","petco","petsmart","autozone","harbor freight","ace hardware","menards","micro center","woot","groupon","expedia","southwest","delta","starbucks","mcdonald's","dunkin","chipotle","domino's","kroger","publix","whole foods","instacart","doordash","grubhub"]
def clean(s): return html.unescape(re.sub(r"<[^>]+>"," ",s or "")).strip()
def price(t):
    m=re.search(r"\$\s?([\d,]+(?:\.\d{2})?)",t); return float(m.group(1).replace(",","")) if m else None
def discount(t):
    m=re.search(r"(\d{1,3})%\s*off",t.lower()); return int(m.group(1)) if m and int(m.group(1))<=100 else None
def coupon(t):
    m=re.search(r"(?:code|promo|coupon)\s*[:\-]?\s*([A-Z0-9]{5,16})\b",t)
    return m.group(1) if m else None
def categorize(t):
    low=t.lower()
    for c,ks in CATS.items():
        if any(k in low for k in ks): return c
    return "More Deals"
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
def fetch(name,url):
    req=urllib.request.Request(url,headers={"User-Agent":"DealPulseBot/1.0 (+https://github.com/Sangeeth-Talluri/dealpulse)"})
    root=ET.fromstring(urllib.request.urlopen(req,timeout=25).read())
    out=[]
    for it in root.iter("item"):
        title=clean(it.findtext("title")); link=(it.findtext("link") or "").strip()
        desc=clean(it.findtext("description"))[:280]
        pub=it.findtext("pubDate") or ""
        try: dt=datetime.strptime(pub,"%a, %d %b %Y %H:%M:%S %z")
        except Exception: dt=datetime.now(timezone.utc)
        age=(datetime.now(timezone.utc)-dt).total_seconds()/3600
        if age>96: continue
        p=price(title)
        out.append({"id":hashlib.sha1(link.encode()).hexdigest()[:12],"title":title,"link":link,"description":desc,
        "price":p,"discount_pct":discount(title+" "+desc),"coupon_code":coupon(title+" "+desc),"category":categorize(title+" "+desc),"store":store(title+" "+desc),"source":name,
        "published":dt.isoformat(),"checked_at":datetime.now(timezone.utc).isoformat(),
        "expires_at":(dt+timedelta(hours=72)).isoformat(),"score":score(title,p,age)})
    return out
def main():
    deals,seen,counts=[],[],{}
    for name,url in FEEDS:
        try:
            got=fetch(name,url); counts[name]=len(got); print(name,len(got))
            for d in got:
                key=re.sub(r"[^a-z0-9]","",d["title"].lower())[:70]
                if key in seen: continue
                seen.append(key); deals.append(d)
        except Exception as e: counts[name]=0; print(name,"ERR",e)
    deals.sort(key=lambda d:-d["score"])
    out={"generated_at":datetime.now(timezone.utc).isoformat(),"count":len(deals),"sources":counts,"deals":deals}
    base=Path(__file__).parent.parent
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
    print("total",len(deals))
if __name__=="__main__": main()
