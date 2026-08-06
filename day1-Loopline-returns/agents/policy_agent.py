"""Policy Analyst agent: classifies a return request and decides the outcome."""
import json

POLICY_RULES = """
Loopline Return Policy:
- Within 30 days of purchase + item damaged/defective -> full refund
- Within 30 days + wrong size/color shipped by Loopline -> full refund
- Within 30 days + customer changed mind -> store credit only, no cash refund
- Past 30 days -> denied, regardless of reason
- Any approved refund/credit over $150 -> route to "needs human approval"
  instead of auto-sending the reply
""".strip()

SYSTEM_PROMPT = f"""You are Loopline's returns policy analyst. Given one customer \
return request, apply the policy rules exactly and output a structured decision.

{POLICY_RULES}

Compute days_since_purchase as (request_date - purchase_date) in days. \
within_policy_window is true only if days_since_purchase <= 30. If not within \
the window, outcome must be "denied" and amount must be 0, regardless of reason. \
Otherwise pick reason_category from the stated reason and the customer's message \
(use the message to resolve ambiguity or contradictions), and set outcome per the \
policy table above. amount is the dollar amount refunded or credited (0 if denied, \
otherwise the item's price). needs_human_approval is true only when the approved \
refund/credit amount is over $150."""

DECISION_SCHEMA = {
    "type": "object",
    "properties": {
        "reason_category": {
            "type": "string",
            "enum": ["damaged", "wrong_size", "changed_mind", "other"],
        },
        "days_since_purchase": {"type": "integer"},
        "within_policy_window": {"type": "boolean"},
        "outcome": {
            "type": "string",
            "enum": ["full_refund", "store_credit", "denied"],
        },
        "amount": {"type": "number"},
        "needs_human_approval": {"type": "boolean"},
        "rationale": {"type": "string"},
    },
    "required": [
        "reason_category",
        "days_since_purchase",
        "within_policy_window",
        "outcome",
        "amount",
        "needs_human_approval",
        "rationale",
    ],
    "additionalProperties": False,
}


def decide(client, model, row):
    user_content = (
        f"order_id: {row['order_id']}\n"
        f"purchase_date: {row['purchase_date']}\n"
        f"request_date: {row['request_date']}\n"
        f"item: {row['item']}\n"
        f"price: {row['price']}\n"
        f"stated_reason: {row['reason']}\n"
        f"customer_message: {row['message']}\n"
    )
    response = client.messages.create(
        model=model,
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        output_config={
            "format": {"type": "json_schema", "schema": DECISION_SCHEMA},
            "effort": "low",
        },
        messages=[{"role": "user", "content": user_content}],
    )
    text = next(b.text for b in response.content if b.type == "text")
    decision = json.loads(text)
    return decision, response.usage
