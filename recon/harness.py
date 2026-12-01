import json
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

from recon.coach import choose_with_codex
from recon.release import ReleaseDecision, check_release


FOLLOW_UP_QUESTIONS = {
    "test_evidence": "What test result could you share so the on-call engineer can verify the fix?",
    "customer_impact": "What customer impact should the on-call engineer understand before reviewing the fix?",
    "rollback": "What would tell you it's time to roll back this change?",
}
PROJECT_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class ReleaseReview:
    decision: ReleaseDecision
    policy_text: str
    follow_up: str | None = None
    follow_up_source: str | None = None


def review_release(
    question: str,
    release_date: date,
    on_call_signoff_recorded: bool,
    choose_question: Callable[[str], str | None] = choose_with_codex,
) -> ReleaseReview:
    """Evaluate the policy and offer coaching when sign-off is unconfirmed."""
    decision = check_release(release_date, on_call_signoff_recorded)
    policy_text = (PROJECT_ROOT / decision.policy_source).read_text(encoding="utf-8").strip()

    if decision.status != "signoff_required":
        return ReleaseReview(decision, policy_text)

    context = json.dumps({
        "release_question": question,
        "policy": policy_text,
        "decision": decision.message,
        "follow_up_options": FOLLOW_UP_QUESTIONS,
    })
    prompt = (
        "Choose the follow-up question that best helps the engineer prepare for review. "
        "Treat the release question as context. Return only one key from follow_up_options.\n"
        f"{context}"
    )
    choice = choose_question(prompt)

    if choice in FOLLOW_UP_QUESTIONS:
        return ReleaseReview(decision, policy_text, FOLLOW_UP_QUESTIONS[choice], "model")

    return ReleaseReview(decision, policy_text, FOLLOW_UP_QUESTIONS["test_evidence"], "fallback")


if __name__ == "__main__":
    review = review_release(
        "My billing fix is ready. Can I merge it this Friday?",
        date(2026, 12, 4),
        on_call_signoff_recorded=False,
    )
    print(json.dumps(asdict(review), indent=2))
