import sys; sys.path.insert(0,'tools')
from taxonomy import TAXONOMY, NAMED, categorize, slug
from ingest import TARGETED, hunt_url
def test_named_categories_exist():
    names={t[0] for t in TAXONOMY}
    for c in ["Laptops","Phones","Printers","Electronics","Air Products","Accessories","Clothes & Fashion","TVs","Refrigerators","Washers & Dryers"]:
        assert c in names and c in NAMED
def test_specific_beats_broad():
    assert categorize("55 inch OLED TV $499")=="TVs"
    assert categorize("MacBook Air laptop deal")=="Laptops"
    assert categorize("iPhone 17 smartphone unlocked")=="Phones"
    assert categorize("Brother laser printer")=="Printers"
    assert categorize("French door refrigerator")=="Refrigerators"
    assert categorize("front load washer and dryer pair")=="Washers & Dryers"
    assert categorize("window air conditioner 8000 BTU")=="Air Products"
    assert categorize("air fryer 5qt")=="Air Products"
    assert categorize("Nike sneakers clearance")=="Clothes & Fashion"
    assert categorize("wireless headphones")=="Electronics"
def test_every_category_has_guide_subs_stores():
    for name,kws,subs,stores,guide,q in TAXONOMY:
        assert kws and len(subs)>=3 and len(stores)>=3 and len(guide)>80
def test_targeted_hunts_cover_named():
    hunted={c for c,q in TARGETED}
    assert set(NAMED) <= hunted
    assert hunt_url("laptop").startswith("https://slickdeals.net/newsearch.php?q=laptop")
def test_slugs():
    assert slug("Washers & Dryers")=="washers-dryers" and slug("Clothes & Fashion")=="clothes-fashion"
