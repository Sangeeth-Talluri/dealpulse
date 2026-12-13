import sys; sys.path.insert(0,'tools')
from ingest import categorize, price, score, store
def test_price(): assert price("TV $1,299.99 shipped")==1299.99 and price("free")==None
def test_cat(): assert categorize("55 inch TV")== "Tech"
def test_score(): assert score("60% off clearance",10,1)>score("thing",10,90)
def test_store(): assert store("at Walmart today")=="Walmart"
from ingest import discount, coupon, FEEDS, CATS
def test_discount(): assert discount("60% off today")==60 and discount("no")==None
def test_coupon(): assert coupon("use code SAVE20 now")=="SAVE20"
def test_coverage(): assert len(FEEDS)>=7 and len(CATS)>=14
