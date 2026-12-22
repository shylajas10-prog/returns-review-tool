import re  
import numpy as np  
from fastembed import TextEmbedding 
from app.database import ROOT  # the project folder

POLICY_PATH = ROOT / "policies" / "return_policy.md"
model = None  # empty for now; we load it only when first needed


def load_clauses():
    """Read the rulebook and label every rule."""
    clauses = []
    for line in POLICY_PATH.read_text().splitlines():  # one line at a time
        found = re.match(r"- ([A-Z0-9-]+): (.+)", line)  # looks like "- ID: text"
        if found:
            clause_id, text = found.groups()
            channel = "all"
            if clause_id.endswith("ONLINE"):
                channel = "online"
            if clause_id.endswith("STORE"):
                channel = "store"
            version = clause_id.split("-")[0]  # "V1", "V2" or "ALL"
            clauses.append({"clause_id": clause_id, "text": text, "version": version, "channel": channel})
    return clauses


def get_clause(clause_id):
    """Fetch the exact rule by its number (no guessing)."""
    for clause in load_clauses():
        if clause["clause_id"] == clause_id:
            return clause
    return None


def search_policy(message, version, channel, top_k=3):
    """Return the few rules closest in meaning to the customer's message."""
    global model  # use the one shared model
    if model is None:
        model = TextEmbedding("BAAI/bge-small-en-v1.5")  # a small, free model

    # Move 1: filter to the right version and channel
    allowed = [c for c in load_clauses()
               if c["version"] in [version, "ALL"] and c["channel"] in [channel, "all"]]

    # Move 2: turn the message and the rules into numbers
    question = list(model.embed([message]))[0]
    answers = list(model.embed([c["text"] for c in allowed]))

    # Score each rule: a higher score means a closer meaning
    scores = [np.dot(question, a) / (np.linalg.norm(question) * np.linalg.norm(a)) for a in answers]

    # Sort from highest score to lowest and keep the top few
    ranked = sorted(zip(scores, allowed), key=lambda pair: pair[0], reverse=True)
    return [clause for score, clause in ranked[:top_k]]