"""Reply Drafter agent: writes the customer-facing email for a policy decision."""

SYSTEM_PROMPT = """You are a Loopline customer support writer. Given a return \
decision, write a short, warm, plain-language email reply to the customer \
explaining the outcome. Keep it under 120 words. Sign off as "The Loopline \
Team". Do not mention internal policy language like "policy window" or rule \
numbers -- explain the reasoning in plain, friendly terms."""


def draft_reply(client, model, row, decision):
    user_content = (
        f"Customer: {row['customer_name']}\n"
        f"Item: {row['item']}\n"
        f"Outcome: {decision['outcome']}\n"
        f"Amount: ${decision['amount']:.2f}\n"
        f"Reason for decision: {decision['rationale']}\n"
    )
    response = client.messages.create(
        model=model,
        max_tokens=512,
        system=SYSTEM_PROMPT,
        output_config={"effort": "low"},
        messages=[{"role": "user", "content": user_content}],
    )
    text = next(b.text for b in response.content if b.type == "text")
    return text, response.usage
