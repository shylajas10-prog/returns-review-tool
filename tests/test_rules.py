import re  
from app.database import ROOT, build_database, get_order
from app.rules import WINDOWS, evaluate_return


# A helper that fetches one demo order from a throwaway database
def demo(folder, order_id):
    build_database(folder / "test.db")
    return get_order(order_id, folder / "test.db")


# Same dates, different channel, different answer
def test_channel(tmp_path):
    online = evaluate_return(demo(tmp_path, "DEMO-001"), 1, "2018-01-25", "changed_mind")
    store = evaluate_return(demo(tmp_path, "DEMO-002"), 1, "2018-01-25", "changed_mind")
    assert online["recommendation"] == "approve"
    assert store["recommendation"] == "refuse"


# Day 30 is accepted, day 31 is not
def test_last_day(tmp_path):
    order = demo(tmp_path, "DEMO-001")
    assert evaluate_return(order, 1, "2018-02-04", "changed_mind")["recommendation"] == "approve"
    assert evaluate_return(order, 1, "2018-02-05", "changed_mind")["recommendation"] == "refuse"


# Hygiene: refused for change of mind, but damage is different
def test_hygiene(tmp_path):
    order = demo(tmp_path, "DEMO-003")
    assert evaluate_return(order, 1, "2018-01-10", "changed_mind")["recommendation"] == "refuse"
    assert evaluate_return(order, 1, "2018-01-10", "damaged", True)["recommendation"] == "approve"
    assert evaluate_return(order, 1, "2018-01-10", "damaged")["recommendation"] == "ask_for_info"


# Missing facts are never guessed
def test_missing(tmp_path):
    order = demo(tmp_path, "DEMO-004")
    assert evaluate_return(order, 1, "2018-01-10", "changed_mind")["recommendation"] == "human_review"
    assert evaluate_return(None, 1, "2018-01-10", "changed_mind")["recommendation"] == "ask_for_info"


# The numbers in the code must match the numbers in the rulebook
def test_policy_matches_code():
    text = (ROOT / "policies" / "return_policy.md").read_text()
    found = re.findall(r"(V\d)-WINDOW-(\w+):.*?(\d+) days", text)
    assert {(v, c.lower()): int(d) for v, c, d in found} == WINDOWS