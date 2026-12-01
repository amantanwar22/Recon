import unittest
from datetime import date

from recon.release import check_release


class FridayReleaseTests(unittest.TestCase):
    def test_friday_without_recorded_signoff_requires_review(self):
        result = check_release(date(2026, 12, 4), on_call_signoff_recorded=False)

        self.assertEqual(result.status, "signoff_required")
        self.assertIn("unconfirmed", result.message)
        self.assertEqual(result.policy_source, "policies/friday-releases.md")

    def test_friday_with_recorded_signoff_meets_the_friday_rule(self):
        result = check_release(date(2026, 12, 4), on_call_signoff_recorded=True)

        self.assertEqual(result.status, "friday_requirement_met")

    def test_thursday_release_is_outside_the_friday_rule(self):
        result = check_release(date(2026, 12, 3), on_call_signoff_recorded=False)

        self.assertEqual(result.status, "friday_rule_not_applicable")
