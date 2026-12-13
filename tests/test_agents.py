import sys; sys.path.insert(0,"tools")
import agents
def test_fleet():
    d=agents.load(); assert len(d["deals"])>0
    assert "score" in agents.roundup(d); assert agents.analytics(d)["count"]==len(d["deals"])
    assert agents.health(d)["missing_links"]==0; assert len(agents.social(d))==5
