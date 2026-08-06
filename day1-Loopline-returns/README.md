# Loopline Returns — starter project

## The company (fake, for practice only)

Loopline is a small online clothing retailer. Right now, a human support rep
manually handles every return request: reads the customer's message, checks
it against the return policy, decides the refund amount, and writes a reply.
It's slow and inconsistent.

## Your task

Design and build a system of AI agents that does this work end to end, using
`sample_data/returns.csv` as the incoming requests.

The operation, broken into stages a human currently does one at a time:
1. Read the customer's return request and figure out the reason (damaged,
   wrong size, changed mind, etc.) and whether it falls within the 30-day
   policy window.
2. Decide the outcome: full refund, store credit, or denied — and the dollar
   amount, based on the policy rules below.
3. Write a short reply email to the customer explaining the decision.
4. Anything over $150 must be flagged for human approval instead of
   auto-approved.

## Return policy rules (give these to your agents)
- Within 30 days of purchase + item damaged/defective → full refund
- Within 30 days + wrong size/color shipped by Loopline → full refund
- Within 30 days + customer changed mind → store credit only, no cash refund
- Past 30 days → denied, regardless of reason
- Any approved refund/credit over $150 → route to "needs human approval"
  instead of auto-sending the reply

## What's provided
- `sample_data/returns.csv` — 8 fake return requests to run your system against
- `agents/` — empty. This is intentional. You decide how many agents to
  create and what each one does.

## What "done" looks like
- A written, plain-language description of your agents and how they hand off
- Working code that processes all 8 rows in the CSV and produces a decision +
  draft reply for each
- Evidence it ran (saved outputs), with token/cost tracking per run
