"""Auto-generates test_runs/run_<id>.md and refreshes TOKEN_MATH.md's run
table from session_logs/cost_log.csv. Called automatically at the end of
main.py -- no manual write-up needed after a run."""
import csv
import os
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_RUNS_DIR = os.path.join(BASE_DIR, "test_runs")
TOKEN_MATH_PATH = os.path.join(BASE_DIR, "TOKEN_MATH.md")
COST_LOG_PATH = os.path.join(BASE_DIR, "session_logs", "cost_log.csv")

RUN_TABLE_START = "<!-- RUN_TABLE_START -->"
RUN_TABLE_END = "<!-- RUN_TABLE_END -->"


def next_run_id():
    if not os.path.isfile(COST_LOG_PATH) or os.path.getsize(COST_LOG_PATH) == 0:
        return 1
    with open(COST_LOG_PATH, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return 1
    return max(int(r["run_id"]) for r in rows) + 1


def write_run_report(run_id, model, command, results, total_input_tokens, total_output_tokens, total_cost):
    all_passed = all(r["verified"] for r in results)

    lines = [
        f"# Test Run #{run_id}",
        "",
        f"- **Timestamp:** {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"- **Input:** `sample_data/returns.csv` — all {len(results)} rows",
        f"- **Command run:** `{command}` (model: `{model}`)",
        "- **Output:** decision + reply per row, with an automatic policy-consistency check "
        "(`scripts/verify_decision.py`, no API call):",
        "",
        "  | order_id | customer | reason | days | outcome | amount | status | verified |",
        "  |---|---|---|---:|---|---:|---|---|",
    ]
    for r in results:
        d = r["decision"]
        mark = "PASS" if r["verified"] else "FAIL"
        lines.append(
            f"  | {r['order_id']} | {r['customer_name']} | {d['reason_category']} | "
            f"{d['days_since_purchase']} | {d['outcome']} | ${d['amount']:.2f} | {r['status']} | {mark} |"
        )
    lines.append("")

    failed = [r for r in results if not r["verified"]]
    if failed:
        lines.append("  **Verification failures:**")
        for r in failed:
            for issue in r["verification_issues"]:
                lines.append(f"  - order {r['order_id']}: {issue}")
        lines.append("")

    lines.append(
        f"- **Pass/Fail:** {'Pass' if all_passed else 'FAIL'} — every row's outcome, amount, and "
        f"needs_human_approval flag is checked in code against the policy rules, independent of the "
        f"model's own output."
    )
    lines.append("- **Notes:** Generated automatically by `scripts/generate_report.py` at the end of `main.py`.")
    lines.append(f"- **Tokens used:** input {total_input_tokens} / output {total_output_tokens} / cost ${total_cost:.4f}")
    lines.append("")

    os.makedirs(TEST_RUNS_DIR, exist_ok=True)
    out_path = os.path.join(TEST_RUNS_DIR, f"run_{run_id:03d}.md")
    with open(out_path, "w") as f:
        f.write("\n".join(lines))
    return out_path, all_passed


def regenerate_token_math():
    """Rebuilds the Per-Run Token Accounting table in TOKEN_MATH.md from
    session_logs/cost_log.csv, which is the single source of truth."""
    if not os.path.isfile(COST_LOG_PATH) or os.path.getsize(COST_LOG_PATH) == 0:
        return

    with open(COST_LOG_PATH, newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        return

    table_lines = [
        "| Run # | Task | Input tokens | Output tokens | Input cost | Output cost | Total cost |",
        "|---|---|---|---|---|---|---|",
    ]
    total_cost = 0.0
    passed_runs = 0
    for r in rows:
        table_lines.append(
            f"| {r['run_id']} | {r['task']} | {r['input_tokens']} | {r['output_tokens']} | "
            f"${float(r['input_cost']):.6f} | ${float(r['output_cost']):.6f} | ${float(r['total_cost']):.6f} |"
        )
        total_cost += float(r["total_cost"])
        if r["passed"].strip().lower() == "true":
            passed_runs += 1

    section = "\n".join(table_lines)
    section += f"\n\n**Total across all runs:** ${total_cost:.6f}"
    if passed_runs:
        section += f"\n\n**Cost per successful (passing) run:** ${total_cost / passed_runs:.6f}"

    with open(TOKEN_MATH_PATH) as f:
        content = f.read()

    if RUN_TABLE_START not in content or RUN_TABLE_END not in content:
        return

    pre, rest = content.split(RUN_TABLE_START, 1)
    _, post = rest.split(RUN_TABLE_END, 1)
    new_content = f"{pre}{RUN_TABLE_START}\n{section}\n{RUN_TABLE_END}{post}"

    with open(TOKEN_MATH_PATH, "w") as f:
        f.write(new_content)
