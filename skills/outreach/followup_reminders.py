#!/usr/bin/env python3
"""Create Apple Reminders for outreach follow-ups that are due.

Usage: python3 followup_reminders.py <tracker.md> [--dry-run] [--list NAME]

Reads every table row in tracker.md whose last cell (the Log) contains
"Follow up <Mon D>" and creates one reminder per row once that date is today
or earlier. A state file (~/.customer-outreach/reminders_sent.json) stops
duplicates, so it is safe to run daily (e.g. from launchd).
Dates have no year; each is read as the nearest such date to today.
"""
import datetime
import json
import os
import re
import subprocess
import sys

STATE = os.path.expanduser("~/.customer-outreach/reminders_sent.json")
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
FOLLOW = re.compile(r"Follow up ([A-Z][a-z]{2}) (\d{1,2})(?::\s*([^|]*))?")


def nearest(mon, day, today):
    cands = []
    for y in (today.year - 1, today.year, today.year + 1):
        try:
            cands.append(datetime.date(y, MONTHS[mon], day))
        except ValueError:
            pass
    return min(cands, key=lambda d: abs((d - today).days))


def strip_md(s):
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return s.replace("**", "").replace("<br>", " ").strip()


def due_rows(md, today):
    out = []
    in_comment = False
    header = []
    for line in md.split("\n"):
        if line.startswith("<!--"):
            in_comment = "-->" not in line
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[-1] == "Log" or "Who" in cells[:3]:
            header = cells
            continue
        m = FOLLOW.search(cells[-1])
        if not m or m.group(1) not in MONTHS:
            continue
        when = nearest(m.group(1), int(m.group(2)), today)
        if when > today:
            continue
        name = strip_md(cells[0])
        if "Who" in header and header.index("Who") > 0 and len(cells) == len(header):
            who = strip_md(cells[header.index("Who")]).split(";")[0].split(",")[0]
            name = f"{who} ({name})" if who and who != "?" else name
        name = name.split(",")[0] if len(name) > 60 else name
        nxt = (m.group(3) or "").strip().rstrip(".")
        out.append((f"{name}|{when.isoformat()}", name, when, nxt))
    return out


def osa_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def create_reminder(lst, title, body):
    script = f'''
tell application "Reminders"
  if not (exists list {osa_str(lst)}) then make new list with properties {{name:{osa_str(lst)}}}
  set d to (current date)
  set hours of d to 9
  set minutes of d to 0
  set seconds of d to 0
  if d < (current date) then set d to (current date) + 60
  make new reminder at end of list {osa_str(lst)} with properties {{name:{osa_str(title)}, body:{osa_str(body)}, remind me date:d}}
end tell'''
    subprocess.run(["osascript", "-e", script], check=True, capture_output=True, text=True)


def main():
    args = sys.argv[1:]
    dry = "--dry-run" in args
    lst = "Outreach"
    if "--list" in args:
        lst = args[args.index("--list") + 1]
    paths = [a for a in args if not a.startswith("--") and a != lst]
    if "--test" in args:  # check Reminders access, e.g. from launchd
        create_reminder(lst, "Outreach reminders: test (delete me)", "Setup check")
        print("test reminder created")
        return
    tracker = paths[0]
    today = datetime.date.today()
    rows = due_rows(open(tracker).read(), today)
    sent = {}
    if os.path.exists(STATE):
        sent = json.load(open(STATE))
    made = 0
    new = [r for r in rows if r[0] not in sent]
    if len(new) > 3:  # one grouped reminder instead of a flood
        title = f"Outreach: {len(new)} follow-ups due, run /outreach"
        body = "; ".join(f"{n} ({x})" if x else n for _, n, _, x in new)
        if dry:
            print("would create:", title, "|", body)
        else:
            create_reminder(lst, title, body)
            for k, *_ in new:
                sent[k] = today.isoformat()
            made = 1
        new = []
    for key, name, when, nxt in new:
        title = f"Follow up: {name}"
        body = f"{'Next: ' + nxt + '. ' if nxt else ''}Due {when:%b} {when.day}. Log it with /outreach when done."
        if dry:
            print("would create:", title, "|", body)
            continue
        create_reminder(lst, title, body)
        sent[key] = today.isoformat()
        made += 1
    if not dry:
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        json.dump(sent, open(STATE, "w"), indent=1)
    print(f"{today}: {len(rows)} due, {made} new reminders")


if __name__ == "__main__":
    main()
