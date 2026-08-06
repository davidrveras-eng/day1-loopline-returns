# Token Math Sheet

## Model & Rates
| Model | Input $/M tokens | Output $/M tokens |
|---|---|---|
| claude-sonnet-5 | $2.00 (intro, through 2026-08-31; $3.00 standard) | $10.00 (intro; $15.00 standard) |

Verified at https://claude.com/pricing as of 2026-08-06.

## Per-Run Token Accounting
| Run # | Task | Input tokens | Output tokens | Input cost | Output cost | Total cost |
|---|---|---|---|---|---|---|
| 1 | Process all 8 `returns.csv` rows (Policy Analyst + Reply Drafter, 2 calls/row) | 9,039 | 2,873 | $0.018078 | $0.028730 | $0.046808 |

**Total across all runs:** $0.046808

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
- **Cost per successful outcome:** $0.046808 ÷ 8 rows = **$0.00585/row** —
  each return request (policy decision + drafted reply) costs just over
  half a cent to process end to end.
