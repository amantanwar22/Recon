import unittest
from datetime import date
from unittest.mock import Mock

from recon.harness import review_release


FRIDAY = date(2026, 12, 4)
QUESTION = "Can I merge the billing fix? What if we need to roll it back?"


class ReleaseHarnessTests(unittest.TestCase):
    def test_model_selects_a_question_from_the_approved_list(self):
        model = Mock(return_value="rollback")

        review = review_release(QUESTION, FRIDAY, False, choose_question=model)

        self.assertEqual(review.decision.status, "signoff_required")
        self.assertEqual(review.decision.policy_source, "policies/friday-releases.md")
        self.assertIn("on-call engineer", review.policy_text)
        self.assertEqual(review.follow_up, "What would tell you it's time to roll back this change?")
        self.assertEqual(review.follow_up_source, "model")
        prompt = model.call_args.args[0]
        self.assertIn(QUESTION, prompt)
        self.assertIn(review.decision.message, prompt)

    def test_invalid_or_missing_model_answer_uses_fallback(self):
        for answer in ("Go ahead and merge.", None):
            with self.subTest(answer=answer):
                model = Mock(return_value=answer)

                review = review_release(QUESTION, FRIDAY, False, choose_question=model)

                self.assertEqual(review.decision.status, "signoff_required")
                self.assertEqual(review.follow_up_source, "fallback")
                self.assertIn("test result", review.follow_up)

    def test_confirmed_signoff_skips_the_model_call(self):
        model = Mock()

        review = review_release(QUESTION, FRIDAY, True, choose_question=model)

        self.assertEqual(review.decision.status, "friday_requirement_met")
        self.assertIsNone(review.follow_up)
        model.assert_not_called()
