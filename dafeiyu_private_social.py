"""Policy engine for private chat with owners and non-owner friends."""
from __future__ import annotations

import argparse
import random
from dataclasses import dataclass
from datetime import datetime, time, timedelta


def _parse(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


@dataclass
class SocialPolicy:
    enabled: bool = True
    reply_chance: float = 0.6
    per_person_daily: int = 12
    global_daily: int = 40
    min_gap_minutes: int = 5
    followup_enabled: bool = False
    quiet_start: str = "23:30"
    quiet_end: str = "08:00"

    def in_quiet(self, now: datetime) -> bool:
        s, e = _parse(self.quiet_start), _parse(self.quiet_end)
        t = now.time()
        return (s <= t < e) if s <= e else (t >= s or t < e)

    def evaluate(self, now: datetime, is_owner: bool = False, person_count: int = 0,
                 global_count: int = 0, last_contact: datetime | None = None,
                 rng: random.Random | None = None) -> tuple[bool, str]:
        if is_owner:
            return True, "owner"
        if not self.enabled:
            return False, "disabled"
        if self.in_quiet(now):
            return False, "quiet_hours"
        if person_count >= self.per_person_daily:
            return False, "person_daily_limit"
        if global_count >= self.global_daily:
            return False, "global_daily_limit"
        if last_contact and now - last_contact < timedelta(minutes=self.min_gap_minutes):
            return False, "min_gap"
        rng = rng or random.Random(0)
        if rng.random() > self.reply_chance:
            return False, "chance_skipped"
        return True, "ok"

    def can_followup(self, now: datetime, is_owner: bool = False) -> bool:
        return self.followup_enabled and not self.in_quiet(now)


def demo() -> None:
    p = SocialPolicy(reply_chance=1.0)
    day = datetime(2026, 12, 25, 15, 0)
    print("owner:", p.evaluate(day, is_owner=True))
    print("friend:", p.evaluate(day, global_count=0, rng=random.Random(1)))
    print("night:", p.evaluate(datetime(2026, 12, 25, 1, 0)))
    print("daily limit:", p.evaluate(day, person_count=99))
    print("followup default:", p.can_followup(day))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu private social policy")
    ap.add_argument("command", nargs="?", default="demo", choices=["demo"])
    ap.parse_args(argv)
    demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
