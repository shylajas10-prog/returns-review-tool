from app.database import build_database, get_order
from app.draft import write_draft
from app.rules import evaluate_return
from app.search import get_clause

message = "My parcel came broken"
build_database()  # make the database from the sample list
order = get_order("DEMO-001")  # step 1: get the facts

# step 3: the rules decide (damaged item, no photo)
decision = evaluate_return(order, 1, "2018-01-25", "damaged")
rule_text = get_clause(decision["rule_id"])["text"]  # step 2: the rule's wording

# step 4: the AI writes, then Python checks
result = write_draft(message, decision, rule_text)
print("SOURCE:", result["source"])
print("PROBLEMS:", result["problems"])
print("REPLY:", result["reply"])