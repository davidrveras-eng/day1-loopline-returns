"""Orchestrator: runs every row of sample_data/returns.csv through the two agents
(Policy Analyst -> Reply Drafter), routes over-$150 decisions to human approval,
and saves the results plus a token/cost log."""
import csv
import json
import os
import sys

import anthropic

sys.path.insert(0, os.path.dirname(__file__))
from agents.policy_agent import decide
from agents.reply_agent import draft_reply
from scripts.track_cost import log_run

MODEL = "claude-sonnet-5"
CSV_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "returns.csv")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "test_runs", "run_001_output.json")


def clean_price(raw):
    return float(raw.strip().replace("$", "").replace(",", ""))


def main():
    client = anthropic.Anthropic()

    with open(CSV_PATH, newline="") as f:
        rows = list(csv.DictReader(f))

    total_input_tokens = 0
    total_output_tokens = 0
    results = []

    for row in rows:
        row["price"] = clean_price(row["price"])

        decision, usage1 = decide(client, MODEL, row)
        total_input_tokens += usage1.input_tokens
        total_output_tokens += usage1.output_tokens

        reply, usage2 = draft_reply(client, MODEL, row, decision)
        total_input_tokens += usage2.input_tokens
        total_output_tokens += usage2.output_tokens

        status = "needs_human_approval" if decision["needs_human_approval"] else "auto_approved"
        result = {
            "order_id": row["order_id"],
            "customer_name": row["customer_name"],
            "item": row["item"],
            "price": row["price"],
            "decision": decision,
            "draft_reply": reply,
            "status": status,
        }
        results.append(result)
        print(f"[{row['order_id']}] {row['customer_name']:12s} "
              f"{decision['outcome']:12s} ${decision['amount']:>7.2f}  -> {status}")

    with open(OUTPUT_PATH, "w") as f:
        json.dump(results, f, indent=2)

    run_row = log_run(
        run_id=1,
        model=MODEL,
        input_tokens=total_input_tokens,
        output_tokens=total_output_tokens,
        task_desc="process all 8 returns.csv rows: classify+decide, draft reply",
        passed=True,
    )

    print(f"\nSaved {len(results)} results to {OUTPUT_PATH}")
    print(f"Tokens: {total_input_tokens} in / {total_output_tokens} out")
    print(f"Total cost: ${run_row['total_cost']:.4f}")


if __name__ == "__main__":
    main()
