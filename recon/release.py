from calendar import FRIDAY
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class ReleaseDecision:
    status: str
    message: str
    policy_source: str = "policies/friday-releases.md"


def check_release(release_date: date, on_call_signoff_recorded: bool) -> ReleaseDecision:
    """Check the Friday rule using Northwind's local production release date."""
    if release_date.weekday() != FRIDAY:
        return ReleaseDecision(
            status="friday_rule_not_applicable",
            message="The planned release falls outside the Friday sign-off rule.",
        )

    if on_call_signoff_recorded:
        return ReleaseDecision(
            status="friday_requirement_met",
            message="On-call sign-off is recorded for this Friday release.",
        )

    return ReleaseDecision(
        status="signoff_required",
        message="On-call sign-off is unconfirmed. Check with the on-call engineer before merging.",
    )
