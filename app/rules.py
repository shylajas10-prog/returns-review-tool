from datetime import date

# Return window in days, looked up by (policy version, channel)
WINDOWS = {
    ("V1", "online"): 30,
    ("V1", "store"): 15,
    ("V2", "online"): 14,
    ("V2", "store"): 7,
}
# Categories treated as hygiene (health/beauty and perfume)
HYGIENE = ["beleza_saude", "perfumaria"]
# The only reasons a reviewer can choose
REASONS = ["changed_mind", "damaged", "wrong_item"]


def result(recommendation, rule_id, explanation, version=None, days=None):
    """Pack the answer in the same shape every time."""
    return {
        "recommendation": recommendation,
        "rule_id": rule_id,
        "explanation": explanation,
        "policy_version": version,
        "days_since_delivery": days,
    }


def evaluate_return(order, item_id, request_date, reason, has_photo=False):
    """Check the questions in order. The first match wins."""
    # Question 1: do we have what we need to start?
    if order is None:
        return result("ask_for_info", "NO-ORDER", "Order not found.")
    if reason not in REASONS:
        return result("ask_for_info", "NO-REASON", "Return reason is unclear.")

    # Find the chosen item in the order (None if it is not there)
    item = None
    for i in order["items"]:
        if i["item_id"] == item_id:
            item = i
    if item is None:
        return result("ask_for_info", "NO-ITEM", "Item not found in this order.")

    # Choose the rulebook version using the ORDER date
    version = "V1" if order["order_date"] < "2018-01-01" else "V2"

    # Question 2: can we trust the delivery date?
    if order["delivery_date"] is None:
        return result("human_review", "ALL-DATE", "Delivery date is missing.", version)
    # Turn the text dates into real dates, then subtract to get days
    delivered = date.fromisoformat(order["delivery_date"])
    days = (date.fromisoformat(request_date) - delivered).days
    if days < 0:
        return result("human_review", "ALL-DATE", "Delivery is after the request date.", version)

    # Question 3: is it too late?
    window = WINDOWS[(version, order["channel"])]
    if days > window:  # ">" means the last day still counts
        rule = f"{version}-WINDOW-{order['channel'].upper()}"  # e.g. V1-WINDOW-STORE
        return result("refuse", rule, f"{days} days passed; the limit is {window}.", version, days)

    # Question 4: is it damaged or the wrong item?
    if reason in ["damaged", "wrong_item"]:
        if has_photo:
            return result("approve", "ALL-DAMAGED", "Photo provided.", version, days)
        return result("ask_for_info", "ALL-DAMAGED", "Please send a photo.", version, days)

    # From here on, the customer simply changed their mind
    # Question 5: is the item excluded, or unknown?
    if item["final_sale"] or item["category"] in HYGIENE:
        return result("refuse", "ALL-EXCLUDED", "Hygiene or final-sale item.", version, days)
    if item["category"] == "unknown":
        return result("human_review", "ALL-CATEGORY", "Item category is unknown.", version, days)

    # Nothing stopped it
    return result("approve", "ALL-STANDARD", "Within the return window.", version, days)