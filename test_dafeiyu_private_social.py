import random
import unittest
from datetime import datetime
import dafeiyu_private_social as mod


class PrivateSocialTest(unittest.TestCase):
    def setUp(self):
        self.p = mod.SocialPolicy(reply_chance=1.0)
        self.day = datetime(2026, 12, 25, 15, 0)

    def test_owner_always_allowed(self):
        self.assertEqual(self.p.evaluate(self.day, is_owner=True), (True, "owner"))

    def test_limits_and_quiet(self):
        self.assertEqual(self.p.evaluate(self.day, person_count=12)[1], "person_daily_limit")
        self.assertEqual(self.p.evaluate(self.day, global_count=40)[1], "global_daily_limit")
        self.assertEqual(self.p.evaluate(datetime(2026, 12, 25, 23, 50))[1], "quiet_hours")
        self.assertEqual(self.p.evaluate(self.day, rng=random.Random(0))[0], True)

    def test_followup_default_off(self):
        self.assertFalse(self.p.can_followup(self.day))


if __name__ == "__main__":
    unittest.main()
