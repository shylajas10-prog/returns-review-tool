from app.search import get_clause, search_policy


# No rule from the wrong version or channel may appear
def test_right_shelf():
    for clause in search_policy("can I return this?", "V2", "online", top_k=10):
        assert clause["version"] in ["V2", "ALL"]
        assert clause["channel"] in ["online", "all"]


# "broken" should find the damaged-item rule
def test_meaning():
    found = search_policy("my parcel came broken", "V2", "online")
    assert "ALL-DAMAGED" in [c["clause_id"] for c in found]


# Looking up a rule by number gives that rule
def test_get_clause():
    assert "30 days" in get_clause("V1-WINDOW-ONLINE")["text"]