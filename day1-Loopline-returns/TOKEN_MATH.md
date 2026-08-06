# Token Math Sheet

## Model & Rates
| Model | Input $/M tokens | Output $/M tokens |
|---|---|---|
| claude-sonnet-5 | $2.00 (intro, through 2026-08-31; $3.00 standard) | $10.00 (intro; $15.00 standard) |

Verified at https://claude.com/pricing as of 2026-08-06.

## Per-Run Token Accounting

This section is generated automatically by `scripts/generate_report.py`
(called at the end of `main.py`) directly from `session_logs/cost_log.csv` —
don't hand-edit between the markers, it gets overwritten on the next run.

<!-- RUN_TABLE_START -->
| Run # | Task | Input tokens | Output tokens | Input cost | Output cost | Total cost |
|---|---|---|---|---|---|---|
| 1 | process all 8 returns.csv rows: classify+decide, draft reply | 9039 | 2873 | $0.018078 | $0.028730 | $0.046808 |

**Total across all runs:** $0.046808

**Cost per successful (passing) run:** $0.046808
<!-- RUN_TABLE_END -->

## Notes
- Tokens counted via the API's own `response.usage` field on every call
  (`input_tokens` / `output_tokens`), summed across both agents for all 8
  rows and logged by `scripts/track_cost.py` to `session_logs/cost_log.csv`.
- Cost control decisions: the Policy Analyst uses `output_config.format`
  (structured JSON output) so there are no retry/parse-repair calls, and
  both agents run at `output_config.effort: "low"` — this is a short
  classification + short-email task, not one that benefits from deep
  reasoning, so low effort keeps quality high while minimizing thinking
  token spend. No caching was used — the system prompts are short and each
  row is a one-shot call, so the 512-token cache minimum wouldn't be hit
  reliably and repeated runs are infrequent.
- **Cost per successful outcome (per return processed):** $0.046808 ÷ 8 rows
  = **$0.00585/row** — the "cost per passing run" row above is the coarser,
  per-run version of the same metric (a "run" here processes all 8 rows at
  once, so right now the two numbers are equal by coincidence of there being
  one run so far).
