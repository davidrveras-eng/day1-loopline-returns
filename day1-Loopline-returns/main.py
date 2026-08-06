"""Orchestrator: runs every row of sample_data/returns.csv through the two agents
(Policy Analyst -> Reply Drafter), routes over-$150 decisions to human approval,
and automatically generates the run report, cost log, and token-math summary --
no manual write-up needed after a run."""
import csv
import json
import os
import sys

import anthropic

sys.path.insert(0, os.path.dirname(__file__))
from agents.policy_agent import decide
from agents.reply_agent import draft_reply
from scripts.track_cost import log_run
from scripts.verify_decision import verify_decision
from scripts.generate_report import next_run_id, write_run_report, regenerate_token_math

MODEL = "claude-sonnet-5"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "sample_data", "returns.csv")
TEST_RUNS_DIR = os.path.join(BASE_DIR, "test_runs")
COMMAND = "python3 main.py"


def clean_price(raw):
    return float(raw.strip().replace("$", "").replace(",", ""))


def main():
    client = anthropic.Anthropic()
    run_id = next_run_id()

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

        verified, verification_issues = verify_decision(row, decision)

        status = "needs_human_approval" if decision["needs_human_approval"] else "auto_approved"
        result = {
            "order_id": row["order_id"],
            "customer_name": row["customer_name"],
            "item": row["item"],
            "price": row["price"],
            "decision": decision,
            "draft_reply": reply,
            "status": status,
            "verified": verified,
            "verification_issues": verification_issues,
        }
        results.append(result)
        mark = "PASS" if verified else "FAIL"
        print(f"[{row['order_id']}] {row['customer_name']:12s} "
              f"{decision['outcome']:12s} ${decision['amount']:>7.2f}  -> {status}  [{mark}]")

    output_path = os.path.join(TEST_RUNS_DIR, f"run_{run_id:03d}_output.json")
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    all_passed = all(r["verified"] for r in results)
    run_row = log_run(
        run_id=run_id,
        model=MODEL,
        input_tokens=total_input_tokens,
        output_tokens=total_output_tokens,
        task_desc="process all 8 returns.csv rows: classify+decide, draft reply",
        passed=all_passed,
    )

    report_path, _ = write_run_report(
        run_id=run_id,
        model=MODEL,
        command=COMMAND,
        results=results,
        total_input_tokens=total_input_tokens,
        total_output_tokens=total_output_tokens,
        total_cost=run_row["total_cost"],
    )
    regenerate_token_math()

    print(f"\nSaved {len(results)} results to {output_path}")
    print(f"Report: {report_path}")
    print(f"Tokens: {total_input_tokens} in / {total_output_tokens} out")
    print(f"Total cost: ${run_row['total_cost']:.4f}")
    print(f"Verified: {'ALL PASS' if all_passed else 'FAILURES -- see report'}")


if __name__ == "__main__":
    main()
