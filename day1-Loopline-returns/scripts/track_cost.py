"""
Minimal token/cost tracker.
Call log_run() after each end-to-end run to append a row to session_logs/cost_log.csv.
Fill in current per-model rates before use -- check https://claude.com/pricing.
"""
import csv
import os
from datetime import datetime

RATES = {
    # model_name: (input_$_per_million, output_$_per_million)
    # Intro pricing through 2026-08-31, verified at https://claude.com/pricing;
    # reverts to $3.00 / $15.00 after that.
    "claude-sonnet-5": (2.00, 10.00),
}

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "session_logs", "cost_log.csv")


def log_run(run_id, model, input_tokens, output_tokens, task_desc="", passed=None):
    in_rate, out_rate = RATES.get(model, (0, 0))
    input_cost = input_tokens / 1_000_000 * in_rate
    output_cost = output_tokens / 1_000_000 * out_rate
    total_cost = input_cost + output_cost

    row = {
        "run_id": run_id,
        "timestamp": datetime.utcnow().isoformat(),
        "task": task_desc,
        "model": model,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "input_cost": round(input_cost, 6),
        "output_cost": round(output_cost, 6),
        "total_cost": round(total_cost, 6),
        "passed": passed,
    }

    file_exists = os.path.isfile(LOG_PATH) and os.path.getsize(LOG_PATH) > 0
    with open(LOG_PATH, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=row.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)

    return row


if __name__ == "__main__":
    # Example usage -- replace with real numbers from each run
    print(log_run(run_id=1, model="claude-sonnet-5", input_tokens=1200, output_tokens=800,
                   task_desc="example task", passed=True))
