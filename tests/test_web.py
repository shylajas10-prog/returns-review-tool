import app.main as main  # the website file

# What Support Rep would type into the form
FORM = {"order_id": "DEMO-001", "item_id": "1", "request_date": "2018-01-25",
        "reason": "damaged", "message": "My parcel came broken"}


def fake_draft(message, decision, rule_text):
    """A stunt double for the AI: instant and free."""
    return {"reply": "Please send a photo.", "source": "ai", "problems": []}


# "monkeypatch" swaps something out, only while the test runs
def test_review_screen(monkeypatch):
    monkeypatch.setattr(main, "write_draft", fake_draft)
    response = main.app.test_client().post("/review", data=FORM)
    assert "Advice: ask_for_info" in response.get_data(as_text=True)


# Changing the decision with no reason must show the red message
def test_override_without_reason(monkeypatch):
    monkeypatch.setattr(main, "write_draft", fake_draft)
    form = dict(FORM, final_decision="approve", override_reason="", reply="Hi")
    response = main.app.test_client().post("/save", data=form)
    assert "Please give a reason" in response.get_data(as_text=True)

# The AI's suggestion fills the form, but no advice is given yet
def test_suggest_only_suggests(monkeypatch):
    monkeypatch.setattr(main, "suggest_reason", lambda message: {"reason": "wrong_item", "note": ""})
    page = main.app.test_client().post("/suggest", data=FORM).get_data(as_text=True)
    assert "AI suggested" in page
    assert "Advice:" not in page  # Support Rep must still click Review