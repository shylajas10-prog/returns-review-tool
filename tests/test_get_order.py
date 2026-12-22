from app.database import build_database, get_order


# "tmp_path" is a throwaway folder that pytest gives us for testing
def test_get_order(tmp_path):
    db = tmp_path / "test.db"
    build_database(db)

    # A known order returns the right facts
    assert get_order("DEMO-001", db)["delivery_date"] == "2018-01-05"
    # A missing delivery date stays empty, not guessed
    assert get_order("DEMO-004", db)["delivery_date"] is None
    # An order that does not exist returns nothing
    assert get_order("NOPE", db) is None
    # A trick input is treated as plain text, so it finds nothing
    assert get_order("x' OR '1'='1", db) is None