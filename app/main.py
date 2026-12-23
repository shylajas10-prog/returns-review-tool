from datetime import date
from flask import Flask, jsonify, render_template, request
# Bring in the pieces you already built
from app.database import build_database, get_order
from app.draft import write_draft
from app.records import DECISIONS, list_reviews, save_review
from app.rules import REASONS, evaluate_return
from app.search import get_clause, search_policy
from app.suggest import suggest_reason

app = Flask(__name__)
build_database()  # make the orders database when the app starts


def run_review(data, reply=None):
    """Run all the steps for one case. "data" is what Meena filled in."""
    # Read and tidy the inputs
    order_id = str(data.get("order_id", "")).strip()
    message = str(data.get("message", ""))[:1000]  # keep at most 1000 letters
    item_id = int(data.get("item_id", 1))  # turn text into a number
    request_date = str(data.get("request_date", ""))
    date.fromisoformat(request_date)  # stops with an error if the date is bad

    order = get_order(order_id)  # look up
    decision = evaluate_return(order, item_id, request_date,
                               data.get("reason", ""), bool(data.get("has_photo")))  # rules
    clause = get_clause(decision["rule_id"])  # the deciding rule

    # Related rules: only possible if we know the version and channel
    related = []
    if decision["policy_version"]:
        found = search_policy(message, decision["policy_version"], order["channel"])
        related = [c for c in found if c["clause_id"] != decision["rule_id"]]  # no repeats

    # Ask the AI for a letter, unless we already have one
    if reply is None:
        rule_text = clause["text"] if clause else decision["explanation"]
        draft = write_draft(message, decision, rule_text)
    else:
        draft = {"reply": reply, "source": "reviewer", "problems": []}

    return {"order": order, "decision": decision, "clause": clause, "related": related, "draft": draft}


def page(form=None, result=None, error=None, saved=False, suggestion=None):
    """Build the screen."""
    return render_template("review.html", form=form or {}, result=result, error=error, saved=saved,
                           suggestion=suggestion, reasons=REASONS, decisions=DECISIONS,
                           history=list_reviews()[:5])


@app.get("/")  # show the empty form
def home():
    return page()

@app.post("/suggest")  # Meena clicks "Suggest reason"
def suggest():
    found = suggest_reason(str(request.form.get("message", ""))[:1000])
    form = request.form.to_dict()  # keep what she already typed
    # If unclear, leave the reason empty so she has to choose
    form["reason"] = "" if found["reason"] == "unclear" else found["reason"]
    return page(form=form, suggestion=found)

@app.post("/review")  # Support Rep clicks "Review"
def review():
    try:
        return page(form=request.form, result=run_review(request.form))
    except (ValueError, TypeError):
        return page(form=request.form, error="Please check the item number and date.")


@app.post("/save")  # Support rep clicks "Save decision"
def save():
    try:
        # The rules run again here, so the advice cannot be faked by the browser
        result = run_review(request.form, reply=request.form.get("reply", ""))
    except (ValueError, TypeError):
        return page(error="Please check the item number and date.")
    try:
        save_review(request.form.get("order_id", ""), result["decision"]["recommendation"],
                    result["decision"]["rule_id"], request.form.get("final_decision", ""),
                    request.form.get("override_reason", ""), result["draft"]["reply"])
    except ValueError as error:  # e.g. changed the decision but gave no reason
        return page(form=request.form, result=result, error=str(error))
    return page(saved=True)


@app.post("/api/review")  # the same review, answered as JSON for programs
def api_review():
    try:
        return jsonify(run_review(request.get_json(silent=True) or {}))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid input"}), 400  # 400 means "bad request"