from app.limit import take_ai_slot


# With a limit of 2, the third call is refused
def test_daily_limit(tmp_path):
    db = tmp_path / "usage.db"
    assert take_ai_slot(db, limit=2)
    assert take_ai_slot(db, limit=2)
    assert not take_ai_slot(db, limit=2)