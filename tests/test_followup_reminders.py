"""Tests for skills/pipeline/followup_reminders.py. Run: python3 -m unittest discover tests"""
import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "pipeline"))
import followup_reminders as fr  # noqa: E402

TODAY = datetime.date(2026, 12, 10)
HEADER = ("| Company | Who | Contact | What happened | Evidence | Outreach | Log |\n"
          "|---|---|---|---|---|---|---|\n")


def due(*rows, today=TODAY):
    return fr.due_rows(HEADER + "\n".join(rows), today)


def row(status, log, company="Pixelwell", who="Dana Ortiz, CTO"):
    return f"| {company} | {who} | LinkedIn; X | trial farming | link, Nov 2026 | {status} | {log} |"


class DueRows(unittest.TestCase):
    def test_contacted_and_overdue_is_due(self):
        self.assertEqual(due(row("Contacted", "LinkedIn Dec 1. Follow up Dec 6: X DM")),
                         [("Dana Ortiz (Pixelwell)|2026-12-06", "Dana Ortiz (Pixelwell)", datetime.date(2026, 12, 6), "X DM")])

    def test_future_follow_up_is_not_due(self):
        self.assertEqual(due(row("Contacted", "LinkedIn Dec 8. Follow up Dec 13: X DM")), [])

    def test_replied_with_reconnect_is_due(self):
        self.assertEqual(len(due(row("Replied", "replied Dec 2. Follow up Dec 9: catch up"))), 1)

    def test_closed_statuses_are_skipped(self):
        for status in ("Not a fit", "Interviewed", "Not contacted"):
            with self.subTest(status=status):
                self.assertEqual(due(row(status, "LinkedIn Dec 1. Follow up Dec 6: X DM")), [])

    def test_no_outreach_column_keeps_old_behavior(self):
        md = ("| Company | Who | Contact | Log |\n|---|---|---|---|\n"
              "| Pixelwell | Dana Ortiz, CTO | LinkedIn | Follow up Dec 6: X DM |")
        self.assertEqual(len(fr.due_rows(md, TODAY)), 1)

    def test_last_follow_up_wins(self):
        rows = due(row("Contacted", "LinkedIn Nov 20. Follow up Nov 25: X; X DM Nov 26. Follow up Dec 20: email"))
        self.assertEqual(rows, [])

    def test_next_step_stops_at_notes(self):
        cases = {
            "Follow up Dec 6: Sam on X. See drafts/pixelwell.md": "Sam on X",
            "Follow up Dec 6: ?; Dec 8: hiring ([Ashby](https://example.com/job))": "?",
            "Follow up Dec 6: LinkedIn DM to Sam; ask Priya who leads it": "LinkedIn DM to Sam",
            "Follow up Dec 6: email hello@pixelwell.example.": "email hello@pixelwell.example",
        }
        for log, want in cases.items():
            with self.subTest(log=log):
                self.assertEqual(due(row("Contacted", log))[0][3], want)


class Plan(unittest.TestCase):
    rows = [(f"P{i} (Co{i})|2026-12-06", f"P{i} (Co{i})", datetime.date(2026, 12, 6), "X DM") for i in range(5)]

    def test_one_reminder_per_row(self):
        out = fr.plan(self.rows[:2], {})
        self.assertEqual([t for t, _, _ in out], ["Follow up: P0 (Co0)", "Follow up: P1 (Co1)"])
        self.assertEqual(out[0][1], "Next: X DM. Due Dec 6. Log it with /pipeline when done.")

    def test_reminded_once_only(self):
        out = fr.plan(self.rows[:2], {"P0 (Co0)|2026-12-06": "2026-12-06"})
        self.assertEqual([t for t, _, _ in out], ["Follow up: P1 (Co1)"])

    def test_new_follow_up_date_reminds_again(self):
        self.assertEqual(len(fr.plan(self.rows[:1], {"P0 (Co0)|2026-12-01": "2026-12-01"})), 1)

    def test_more_than_three_are_grouped_and_all_marked(self):
        out = fr.plan(self.rows, {})
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0][0], "Outreach: 5 follow-ups due, run /pipeline")
        self.assertEqual(len(out[0][2]), 5)


if __name__ == "__main__":
    unittest.main()
