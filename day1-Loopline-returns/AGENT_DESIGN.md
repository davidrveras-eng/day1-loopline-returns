# Agent design

## The operation, in one paragraph

A Loopline support rep currently reads each return request end to end: figures
out why the item is coming back, checks the purchase date against the 30-day
policy window, decides the refund outcome and dollar amount, and writes a
reply email — escalating to a manager first if the amount is large. Input is
one row of `returns.csv` (order, dates, item, price, stated reason, and the
customer's free-text message). Output is a decision (outcome, amount, and
whether it needs human sign-off) plus a drafted reply email.

## Agents

### Agent 1: Policy Analyst
- **What it does:** Reads one return request and decides the outcome under
  Loopline's return policy.
- **What it's given:** `order_id`, `purchase_date`, `request_date`, `item`,
  `price`, the stated reason code, and the customer's free-text message —
  plus the full policy rules text in its system prompt.
- **How it thinks:** Computes days between `purchase_date` and
  `request_date` to check the 30-day window; matches the stated reason (and
  the free-text message, in case it clarifies or contradicts the reason
  code) against the four policy branches — damaged/defective, wrong
  size/color shipped by Loopline, changed mind, or past the window; sets the
  dollar amount (full price for a refund, full price as store credit, or $0
  for a denial); flags `needs_human_approval` whenever the approved amount
  is over $150. Returns a structured JSON decision, not prose, via the API's
  structured-output constraint, so there's nothing for the next agent to
  misparse.
- **What it hands off:** A JSON object —
  `{reason_category, days_since_purchase, within_policy_window, outcome,
  amount, needs_human_approval, rationale}` — to the Reply Drafter, and to
  the orchestrator, which uses `needs_human_approval` for routing.

### Agent 2: Reply Drafter
- **What it does:** Writes a short, plain-language email to the customer
  explaining the decision.
- **What it's given:** The customer's name and item, plus the Policy
  Analyst's decision (outcome, amount, rationale) — not the raw policy text
  or the original customer message.
- **How it thinks:** Translates the structured decision into a warm,
  concise explanation in Loopline's voice, without leaking internal policy
  language ("30-day window", "policy rule 3") into the customer-facing text.
- **What it hands off:** A draft email string to the orchestrator, which
  either sends it automatically (amount ≤ $150) or routes it to the
  "needs human approval" queue instead of auto-sending (amount > $150).

## Handoff diagram

```
returns.csv row -> Policy Analyst -> [decision JSON] -> Reply Drafter -> [draft email]
                                            |
                                            v
                                   needs_human_approval? -> orchestrator routes to
                                   auto-send queue or human-review queue
```

## Human-in-the-loop rule

Any row where the Policy Analyst's approved refund or store-credit amount is
over $150 is routed to "needs human approval." The draft reply is still
generated — so a reviewer has something to approve or edit — but the
orchestrator marks it held rather than auto-sent. This is a plain amount
check on the decision JSON, done by the orchestrator itself, not by either
agent, so the routing logic can't be talked out of itself by a persuasive
customer message.

## Why this many agents, not more or fewer

Two agents, not three and not one. Classify (read the reason, check the
date) and decide (apply the outcome + amount rule) were combined into one
"Policy Analyst" agent because they're the same skill — reading structured
facts against a fixed rule table — and splitting them would add a handoff
with no real benefit, just two calls doing arithmetic on the same three
inputs. The Reply Drafter stays separate because its job — writing in
Loopline's customer-facing voice — is a genuinely different skill from
applying policy, and keeping it separate means the drafter never sees the
raw customer message or the policy text, which keeps it from re-litigating
the decision or leaking internal rule language into the email. A single
combined agent would work, but it would conflate "what does the policy say"
with "how do we say it to a customer" — exactly the seam a human team
already draws between a policy/claims role and a support-writing role.
