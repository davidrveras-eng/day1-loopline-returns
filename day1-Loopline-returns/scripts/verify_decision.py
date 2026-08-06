"""Deterministic, code-based check that a Policy Analyst decision actually
follows Loopline's return policy -- independent of the model, no API calls."""
from datetime import datetime

_REASON_TO_OUTCOME = {
    "damaged": "full_refund",
    "wrong_size": "full_refund",
    "changed_mind": "store_credit",
}


def _parse_date(value):
    return datetime.strptime(value.strip(), "%m/%d/%Y")


def verify_decision(row, decision):
    """Returns (passed: bool, issues: list[str])."""
    issues = []

    purchase = _parse_date(row["purchase_date"])
    request = _parse_date(row["request_date"])
    expected_days = (request - purchase).days
    expected_within_window = expected_days <= 30

    if decision["days_since_purchase"] != expected_days:
        issues.append(
            f"days_since_purchase={decision['days_since_purchase']} but "
            f"purchase_date/request_date compute to {expected_days}"
        )
    if decision["within_policy_window"] != expected_within_window:
        issues.append(
            f"within_policy_window={decision['within_policy_window']} but "
            f"{expected_days} days computes to {expected_within_window}"
        )

    if not expected_within_window:
        if decision["outcome"] != "denied":
            issues.append(
                f"past the 30-day window but outcome={decision['outcome']!r}, expected 'denied'"
            )
        if decision["amount"] != 0:
            issues.append(f"past the 30-day window but amount=${decision['amount']}, expected $0")
    else:
        expected_outcome = _REASON_TO_OUTCOME.get(decision["reason_category"])
        if expected_outcome and decision["outcome"] != expected_outcome:
            issues.append(
                f"reason_category={decision['reason_category']!r} within window should be "
                f"{expected_outcome!r}, got outcome={decision['outcome']!r}"
            )
        if decision["outcome"] in ("full_refund", "store_credit") and decision["amount"] != row["price"]:
            issues.append(
                f"outcome={decision['outcome']!r} but amount=${decision['amount']} != "
                f"item price ${row['price']}"
            )

    expected_needs_approval = decision["amount"] > 150
    if decision["needs_human_approval"] != expected_needs_approval:
        issues.append(
            f"needs_human_approval={decision['needs_human_approval']} but amount="
            f"${decision['amount']} makes the correct value {expected_needs_approval}"
        )

    return (len(issues) == 0, issues)
