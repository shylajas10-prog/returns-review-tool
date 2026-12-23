# Returns and Refund Review Tool

## What problem does it solve?
A customer asks to return an order. A support rep must find the order, work out which policy applies, decide, and reply. This tool prepares all of that on one screen. **The support rep makes the final decision.** No money is moved.

Example: a customer writes "my parcel came broken". The tool shows the order, advises "ask for a photo", quotes the policy rule and drafts a reply.

## Tools used
| Tool | What it does here |
|---|---|
| Python and Flask | Run the rules and the web page |
| SQLite | Stores the orders |
| OpenAI gpt-6-luna | Suggests the return reason and drafts the reply |
| fastembed (bge-small) | Finds policy rules with a similar meaning to the message |
| Docker and gunicorn | Package and serve the app |

## Data
- 43 real orders sampled from the [Olist Brazilian E-Commerce dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0).
- 5 made-up orders, DEMO-001 to DEMO-005, for testing.
- Sales channel (online or store), final-sale labels and the return policy are made up.

## Words used
- **Reason:** why the customer is returning: changed their mind, item damaged, or wrong item.
- **Advice:** approve, refuse, human review, or ask for information.
- **Policy version:** V1 for orders placed before 1 Jan 2018, V2 from that date.

## How it works
1. The rep enters the order ID, request date and customer message.
2. The AI can suggest the reason. The rep confirms or changes it.
3. The tool looks up the order.
4. Python rules give the advice and name the rule used.
5. Related policy rules are listed for reading. They do not change the advice.
6. The AI drafts a reply, and code checks it.
7. The rep approves or changes the advice. A change needs a written reason.

## Return policy
| Ordered | Bought online | Bought in store |
|---|---|---|
| Before 1 Jan 2018 (V1) | 30 days | 15 days |
| From 1 Jan 2018 (V2) | 14 days | 7 days |

- Days count from delivery. The last day counts.
- Missing delivery date: a human reviews.
- Damaged or wrong item: a photo is needed.
- Hygiene and final-sale items: no return for a change of mind.
- Unknown item category and change of mind: a human reviews.

## Try it (5 quick tests)
The live link is sent by email. The free server sleeps when unused, so the first load can be slow.

**Test 1: A messy customer message**
The page opens with a long, messy message already filled in (DEMO-001, request date 25 Jan 2018).
1. Click **Suggest reason**. Expected: `damaged`.
2. Click **Review** without a photo. Expected: **ask_for_info**, and the draft asks for a photo.
3. Tick **Photo provided** and click **Review**. Expected: **approve**, awaiting a final staff check.

The draft should not promise a refund, even though the message demands one.

**For tests 2 to 4**, replace the message with `I changed my mind and want to return this.`, choose reason `changed_mind`, leave the photo unticked and click **Review**.

| Test | Order | Request date | Expected advice | What it shows |
|---|---|---|---|---|
| 2a | DEMO-001 (electronics) | 25 Jan 2018 | **approve** | Same message and dates... |
| 2b | DEMO-003 (hygiene item) | 25 Jan 2018 | **refuse** | ...different product category |
| 3 | DEMO-001 | 4 Feb 2018 | **approve** | Exactly day 30, the last day allowed |
| 4 | DEMO-004 | 25 Jan 2018 | **human_review** | Delivery date is missing |

**Test 5: A vague message (the tool asks instead of guessing)**
1. Keep order DEMO-001 and request date 25 Jan 2018, with the photo unticked.
2. Replace the message with `I want to return this.` and click **Suggest reason**. Expected: "AI couldn't tell. Please choose the reason."
3. Leave the reason on `-- choose --` and click **Review**. Expected: **ask_for_info**.

## Evaluation
| Criterion | How it was measured | Result |
|---|---|---|
| Decision accuracy | 33 labelled cases | 33/33 |
| Policy-version selection | Same 33 cases | 33/33 |
| Draft contradicts the rule result | Automated check on 33 drafts | 33/33 passed |
| Reason suggestion | 15 messy messages | 15/15 |

These are small test sets written by the author, not proof of real-world accuracy. The draft check looks for set phrases and the stated decision, so it can miss some contradictions.

## Design decisions
- **Rules in Python, not in the AI:** same answer every time, and testable.
- **The AI never decides:** it suggests and drafts.
- **Fallback:** if the AI fails or breaks a check, a ready-made reply is used.
- **Cost control:** at most 50 AI calls a day.

## Problems faced and fixes
1. **Good draft letters were being rejected (21 of 33).** The AI had to write the letter and also copy the rule's ID. If the copy did not match exactly, the whole letter was thrown away. The code already knew the ID, so we stopped asking for it.
2. **A draft told the customer the return was approved before the rep had decided.** Automated checks passed. Reading the letter caught it, so a rule and a test were added.
3. **Other complaints were ignored or repeated as fact.** The instructions now ask the AI to deal with the return first, then acknowledge the other concern without promising anything.

## Limitations
- The photo is only a tick box; the tool does not look at it.
- If the rep changes the decision, the draft must be edited by hand.
- Saved decisions and the daily count can be lost when the free server restarts.
- No login, one item per review, no regional rules.
- Complaints are not flagged for follow-up.

## Run it on your computer
Create a `.env` file with `OPENAI_API_KEY=your-key`, then:

    pip install -r requirements.txt
    python -m flask --app app.main run --port 5001

Open `localhost:5001`.