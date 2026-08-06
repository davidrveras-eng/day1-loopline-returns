# Token Math Sheet

## Model & Rates
| Model | Input $/M tokens | Output $/M tokens |
|---|---|---|
| e.g. claude-sonnet-5 | $X.XX | $X.XX |

> Pull current rates from https://claude.com/pricing or the API docs at build time — don't assume from memory, pricing changes.

## Per-Run Token Accounting
| Run # | Task | Input tokens | Output tokens | Input cost | Output cost | Total cost |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |

**Total across all runs:** $__

## Notes
- How tokens were counted (API usage field vs. estimated via tokenizer)
- Any caching, batching, or prompt-optimization decisions that reduced cost
- Cost per successful outcome (total cost ÷ number of passing runs) — a strong metric to highlight
