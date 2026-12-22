import pytest
from app.records import list_reviews, save_review


# Changing the decision without saying why must fail
def test_override_needs_reason(tmp_path):
    with pytest.raises(ValueError):  
        save_review("DEMO-001", "refuse", "X", "approve", "  ", "Hi", tmp_path / "r.db")


# With a reason, it is saved and marked as an override
def test_override_is_saved(tmp_path):
    db = tmp_path / "r.db"
    save_review("DEMO-001", "refuse", "X", "approve", "Loyal customer", "Hi", db)
    assert list_reviews(db)[0]["overridden"] == 1