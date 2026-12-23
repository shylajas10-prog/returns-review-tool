from app.draft import check_draft

# The rules have said: refuse
DECISION = {"recommendation": "refuse", "rule_id": "V1-WINDOW-STORE"}


def letter(stated, reply):
    """Build a fake AI answer."""
    return {"stated_decision": stated, "cited_rule": "V1-WINDOW-STORE", "reply": reply}


def test_good_letter_passes():
    assert check_draft(letter("refuse", "Sorry, the return window has closed."), DECISION) == []


def test_wrong_decision_is_caught():
    assert check_draft(letter("approve", "Sorry, the window has closed."), DECISION) != []


# The label is right but the words promise money: still caught
def test_false_promise_is_caught():
    assert check_draft(letter("refuse", "We will refund you today."), DECISION) != []

# Even when the advice is approve, the letter must not announce approval
def test_early_approval_is_caught():
    decision = {"recommendation": "approve", "rule_id": "ALL-DAMAGED"}
    assert check_draft(letter("approve", "Your return is approved."), decision) != []
