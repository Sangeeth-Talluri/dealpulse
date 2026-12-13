#!/usr/bin/env python3
"""DealPulse taxonomy: every product family a deal hunter wants, one page each.
Order matters: specific categories match before broad ones (a TV is TVs, not Electronics)."""
import re

# name, keywords, subcategories, top stores, buying guide, targeted hunt query (None = general feeds only)
TAXONOMY = [
 ("Laptops", ["laptop","macbook","chromebook","notebook pc","gaming laptop","thinkpad","xps","surface laptop","ideapad","vivobook","pavilion","inspiron"],
  ["MacBooks","Windows laptops","Chromebooks","Gaming laptops","2-in-1s","Refurbished"],
  ["Best Buy","Dell","Lenovo","HP","Apple","Amazon","Newegg","Micro Center","Walmart"],
  "Match the chip and RAM to the job: 16GB RAM is the 2026 floor for school and office, Apple M-series for battery life, discrete GPU only if you game or edit video. Watch student discounts stacking with sale prices — the hunt checks both.",
  "laptop"),
 ("TVs", ["tv","television","oled","qled","mini-led","mini led","4k tv","smart tv","roku tv","fire tv","the frame"],
  ["OLED","QLED / Mini-LED","4K Smart TVs","Budget TVs","TV mounts & soundbars"],
  ["Best Buy","Walmart","Amazon","Costco","Samsung","LG","BrandsMart USA"],
  "Size first, panel second: OLED for movies and dark rooms, Mini-LED/QLED for bright rooms and sports. A real deal is priced against the same model's 90-day low, not the inflated list price — DealPulse scores every TV that way and expires stale listings hourly.",
  "tv"),
 ("Phones", ["iphone","galaxy s","pixel","smartphone","unlocked phone","galaxy z","oneplus","moto g","phone deal"],
  ["iPhone","Samsung Galaxy","Google Pixel","Unlocked phones","Carrier deals","Trade-in offers"],
  ["Apple","Samsung","Best Buy","Amazon","Walmart","Target","Carrier stores"],
  "Unlocked beats carrier-locked unless the trade-in math truly wins over 24-36 months. Compare total cost (phone + plan + fees), not the monthly teaser. DealPulse flags carrier deals separately from unlocked prices.",
  "iphone OR galaxy OR pixel OR smartphone"),
 ("Printers", ["printer","laser printer","inkjet","ecotank","pixma","officejet","laserjet","3d printer","label printer"],
  ["Laser printers","Inkjet / EcoTank","3D printers","Label printers","Ink & toner"],
  ["Amazon","Best Buy","Staples","Office Depot","Walmart","HP","Brother"],
  "Cheap printer, expensive ink is the oldest trap in tech. Tank printers (EcoTank/Smart Tank) cost more upfront and far less per page; laser wins for text volume. Always price the first year of ink before you buy.",
  "printer"),
 ("Refrigerators", ["refrigerator","fridge","french door","side-by-side refrigerator","mini fridge","freezer"],
  ["French door","Side-by-side","Top/bottom freezer","Mini fridges","Garage-ready"],
  ["Home Depot","Lowe's","Best Buy","AJ Madison","Costco","Samsung","LG","BrandsMart USA"],
  "Measure the doorway, not just the kitchen slot — depth with doors open decides most returns. Counter-depth looks built-in but holds less. Holiday weekends (July 4th, Labor Day, Black Friday) are when fridge prices truly drop; the hunt watches all year.",
  "refrigerator"),
 ("Washers & Dryers", ["washer","dryer","washing machine","laundry pair","front load","top load washer","washer dryer"],
  ["Front-load washers","Top-load washers","Electric dryers","Gas dryers","Stackable / laundry pairs"],
  ["Home Depot","Lowe's","Best Buy","AJ Madison","Costco","Samsung","LG"],
  "Buy the pair together during appliance events for the deepest bundle discount, and confirm gas vs electric dryer hookup before ordering. Front-loaders clean better and use less water; top-loaders are cheaper to repair.",
  "washer OR dryer OR laundry pair"),
 ("Air Products", ["air conditioner","window ac","portable ac","mini split","air fryer","air purifier","hepa","humidifier","dehumidifier","ceiling fan","tower fan","space heater"],
  ["Air conditioners","Air fryers","Air purifiers","Fans","Humidifiers","Heaters"],
  ["Amazon","Walmart","Home Depot","Lowe's","Best Buy","Target","Costco"],
  "For AC, BTU must match room size — oversized units short-cycle and leave humidity behind. For purifiers, the filter replacement cost matters more than the sticker. Air fryers: basket size in quarts decides whether dinner for four fits.",
  "air conditioner OR air fryer OR air purifier"),
 ("Accessories", ["phone case","charger","charging cable","usb-c cable","power bank","wireless charger","magsafe","screen protector","earbuds case","watch band","backpack","wallet","sunglasses","belt","hat"],
  ["Phone accessories","Chargers & cables","Power banks","Cases & protection","Bags & wallets","Wearable accessories"],
  ["Amazon","Walmart","Target","Best Buy","Anker","Spigen","eBay"],
  "Accessories are where fake discounts live — a $40 cable 'marked down' to $9 was always $9. DealPulse scores against street price and flags inflated MSRPs so the small stuff stays honest.",
  "charger OR power bank OR phone case"),
 ("Clothes & Fashion", ["shoes","sneaker","jacket","shirt","dress","nike","adidas","clothing","jeans","hoodie","sweater","pajamas","leggings","coat","boots","sandals","activewear","underwear","socks"],
  ["Shoes & sneakers","Men's clothing","Women's clothing","Kids' clothing","Activewear","Clearance"],
  ["Nike","Adidas","Gap","Old Navy","Macy's","Kohl's","Target","Nordstrom","Amazon"],
  "Clearance stacking is the fashion game: sale price plus coupon code plus cashback. Know your size in each brand before the drop, because the best sizes sell out first. The hunt surfaces stackable codes on every card.",
  "clothing clearance"),
 ("Electronics", ["monitor","headphone","earbud","tablet","ssd","gpu","keyboard","mouse","speaker","smartwatch","camera","router","airpods","computer","desktop","drone","projector","soundbar","hard drive","memory card","streaming stick"],
  ["Audio","Monitors","Tablets","PC parts","Cameras","Smart home","Wearables"],
  ["Best Buy","Amazon","Newegg","Walmart","Target","Costco","Micro Center","B&H"],
  "Electronics prices move weekly. DealPulse re-checks hourly, scores against recent lows, and expires dead listings so you never chase a price that vanished yesterday.",
  "electronics"),
 ("Gaming", ["xbox","playstation","ps5","nintendo","steam","controller","video game","gaming headset","gaming chair"],
  ["Consoles","Games","Controllers","PC gaming","Gaming chairs"],
  ["GameStop","Best Buy","Amazon","Walmart","Target","Steam"],
  "Console bundles beat console discounts; game prices crash 6-12 months after launch. The hunt tracks both so you buy the bundle now and the games later.",
  "ps5 OR xbox OR nintendo"),
 ("Home & Kitchen", ["vacuum","kitchen","mattress","furniture","lamp","cookware","coffee maker","patio","grill","dishwasher","microwave","oven","range","sofa","desk","chair","bedding","towel"],
  ["Kitchen appliances","Furniture","Vacuums","Mattresses","Patio & grill","Major appliances"],
  ["Amazon","Walmart","Target","Home Depot","Lowe's","Wayfair","IKEA","Costco","Kohl's"],
  "Appliance events and open-box deals are where home money is saved. Measure twice, check delivery and haul-away fees, and let the hunt watch prices while you decide.",
  "kitchen appliance OR vacuum OR mattress"),
 ("Tools & DIY", ["drill","tool set","wrench","pressure washer","leaf blower","dewalt","milwaukee","ryobi","ladder","saw","impact driver","tool box"],
  ["Power tools","Hand tools","Outdoor power","Tool storage"],
  ["Home Depot","Lowe's","Harbor Freight","Ace Hardware","Amazon","Acme Tools"],
  "Battery platform loyalty pays: one brand's batteries across every tool. Holiday tool events (Father's Day, Black Friday) bring free-battery bundles worth more than the discount itself.",
  "power tool"),
 ("Grocery", ["grocery","coffee beans","snack","protein","vitamin","supplement","pantry","cereal","olive oil"],
  ["Pantry staples","Coffee","Snacks","Vitamins & supplements"],
  ["Amazon","Walmart","Costco","Kroger","Target","Aldi"],
  "Subscribe-and-save stacking plus coupon codes is the grocery edge. Unit price, not package price, decides the real deal.",
  None),
 ("Beauty", ["skincare","shampoo","toothbrush","razor","beauty","perfume","makeup","serum","sunscreen","hair dryer"],
  ["Skincare","Hair care","Makeup","Fragrance","Personal care"],
  ["Sephora","Ulta","Amazon","Target","CVS","Walgreens"],
  "Beauty deals peak during Ulta/Sephora event weeks; gift-with-purchase often beats the percent-off. Watch expiration dates on clearance skincare.",
  None),
 ("Kids", ["lego","toy","kids","baby","stroller","diaper","board game","action figure"],
  ["Toys & LEGO","Baby gear","Kids' clothing","Games"],
  ["Amazon","Walmart","Target","LEGO","Carter's"],
  "Toy prices bottom out before holidays and during summer clearance. LEGO rarely discounts deep — 20-30% off is a buy signal.",
  None),
 ("Pets", ["dog food","cat food","pet","chewy","litter","aquarium","dog toy","cat tree"],
  ["Dog supplies","Cat supplies","Pet food","Aquarium"],
  ["Chewy","Petco","PetSmart","Amazon","Walmart"],
  "Autoship discounts plus first-order promos stack on pet food. Price per pound decides; brand loyalty is expensive.",
  None),
 ("Auto", ["tire","dash cam","motor oil","jump starter","car wash","auto parts","car seat cover","floor mats"],
  ["Tires","Car electronics","Maintenance","Accessories"],
  ["AutoZone","Advance Auto","Amazon","Walmart","Costco","Discount Tire"],
  "Tire rebates cycle by brand every month — waiting for your brand's window saves $70-110 a set. The hunt flags rebate windows as they open.",
  None),
 ("Travel", ["flight","hotel","airline","vacation","cruise","luggage","rental car","travel deal"],
  ["Flights","Hotels","Cruises","Luggage","Vacation packages"],
  ["Expedia","Southwest","Delta","Booking.com","Hotels.com"],
  "Mistake fares die in hours; flexible dates save more than any code. DealPulse timestamps every travel deal so you know if it's still alive.",
  None),
 ("Health", ["fitness","yoga","dumbbell","treadmill","massage","thermometer","blood pressure","protein powder","exercise bike"],
  ["Fitness equipment","Wellness","Supplements","Recovery"],
  ["Amazon","Walmart","Dick's Sporting Goods","Target"],
  "January and Black Friday are fitness-equipment seasons. Adjustable dumbbells replace a whole rack for apartment budgets.",
  None),
 ("Local & Food", ["restaurant","pizza","burger","doordash","grubhub","takeout","free fries","bogo entree"],
  ["Restaurant deals","Fast food","Delivery promos","Local events"],
  ["DoorDash","Grubhub","McDonald's","Domino's","Starbucks","Dunkin"],
  "App-exclusive offers beat menu prices every time. Stack restaurant promos with cashback cards for the deepest cut.",
  None),
 ("Gift Cards", ["gift card","egift","giftcard"],
  ["Discounted gift cards","Restaurant cards","Retail cards"],
  ["Amazon","Costco","Sam's Club","BJ's","Raise"],
  "Discounted gift cards are an instant extra 5-20% off at stores you'd shop anyway. Buy only from warehouse clubs and verified sellers.",
  None),
]

NAMED = ["Laptops","Phones","Printers","Electronics","Air Products","Accessories",
         "Clothes & Fashion","TVs","Refrigerators","Washers & Dryers"]
CATS = {name: kws for name, kws, *_ in TAXONOMY}

def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

def _hit(kw, low):
    if len(kw) <= 3 or " " not in kw:
        return re.search(r"\b" + re.escape(kw) + r"s?\b", low) is not None
    return kw in low

def categorize(text, description=""):
    # Title decides; description only breaks a title tie (descriptions mention
    # unrelated products and caused fridge/air miscategorizations).
    for chunk in (text, description):
        low = (chunk or "").lower()
        if not low: continue
        for name, kws, *_ in TAXONOMY:
            if any(_hit(k, low) for k in kws):
                return name
    return "More Deals"
