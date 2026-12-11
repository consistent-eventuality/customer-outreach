---
name: pipeline
description: Daily customer-discovery outreach check and log. Shows who is due for a follow-up, what's drafted but not sent, and upcoming calls, with follow-up drafts ready to paste. Also updates the tracker from plain-language notes like "sent dana on linkedin", "sam replied, call thursday", "priya said no". Use when the user says "pipeline", "outreach", "who's due", "follow ups", or reports sending a message or getting a reply.
---

# pipeline

You keep the user's outreach tracker current and tell them what to do today. You never send anything yourself.

## Load

1. Read `~/.customer-outreach/config.md`. If it's missing, tell the user to run `/reach` once, which sets it up.
2. Read the tracker named by the config's `tracker` line. See `tracker-backends.md` next to this file. With no `tracker` line, use `<data_dir>/tracker.md`. Updates use that backend's status mapping.
3. Get today's date by running `date +%Y-%m-%d`. Don't guess it.
4. Research and drafts for a company live in `<data_dir>/drafts/<company-slug>.md`. The slug is lowercase with hyphens, e.g. `carolina-cloud`. The file may not exist yet.

## If the user reported something, update first

Parse their note into tracker changes. Match people by first name or company.

- **"Send X" means they sent it.** You never send anything, so "send message to X" or "sent X" is a report. Log it, and don't offer to send it.
- **A name with no verb** (just "mia"): show that person's row and ask what happened. Change nothing.
- **Several events in one note** ("dana replied, call thursday"): apply them in order, and the last one sets the final state.
- **Screenshots work.** If the user pastes screenshots of sent mail, LinkedIn invitations or DMs, log every person in them. Use the dates the screenshot shows ("2 days ago", "Saturday"), counting back from today.
- **Send dates:** "sent X" with no date means today. Only add "send date assumed today" to notes, and ask, when the user is clearly catching up on past sends (a batch, screenshots, "already sent").
- **New people** not in the tracker get a new row with the details you know. Put `?` for anything unknown, and ask for the missing company or role in one line.
- **Ambiguous match** (two people with the same first name): ask before changing anything.

| They said | Change |
|---|---|
| sent X on <channel>, and X has no prior send | status `sent`, channel, sent = today, follow_up = today + `follow_up_days`, next = "follow up on <channel 2>" |
| sent X on <channel>, and X is already `sent` or `followed-up` | treat it as a follow-up (next row) |
| followed up X on <channel> | status `followed-up`. Keep the original sent date and add "<old channel> <date>" to notes. channel = the new channel, follow_up = today + `follow_up_days`, next = "follow up on <following channel>". Use "mark cold" only when every channel in the planned order has been tried. If you don't know the next channel, write "follow up on ?" and ask |
| X replied | status `replied`, follow_up blank, next = "reply", add "replied <date>" to notes (offer a reply draft if they paste the message) |
| call with X on <date> | status `call-booked`, follow_up = the call date, next = "prep call". Write prep notes (their evidence and 3 questions) and save them right away under `## Call prep` in the drafts file, creating the file if it's missing |
| X said no, or not interested | status `done`, follow_up blank, next blank, reason in notes |
| skip X | status `skip`, follow_up blank, next blank |
| mark X cold | status `cold`, follow_up blank, next blank |

**Follow-up dates land on send days.** Every follow_up you compute (today + `follow_up_days`) follows these rules:
- If it falls outside the config's `send_days` (default Mon-Fri), move it to the next send day.
- If that day already has `max_follow_ups_per_day` (default 10) follow-ups due, use the next send day with room. Check this with the tracker's other follow-up dates.
- Leave dates the user or the other person chose as they are: call dates, and reconnects they asked for, like "catch up in January".

**Where "channel 2" comes from:** take it from the channel order in the drafts file. If there's no drafts file, pick the next channel the row shows a profile for: LinkedIn, X or email. If there isn't one, write "follow up on ?" and ask.

Show the changed rows as a short diff, then write the tracker.

## Then the daily view

Print the following, skipping any empty section.

**If today isn't a send day** (a weekend by default), open with one line that says so. Then list what's due as "due next <send day>", not as things to send now. Many people ignore work messages on weekends, and a Monday pile buries them. Email can be written now with scheduled send for the next send day's morning, in the recipient's time zone. Offer to move any follow-ups that already fall on non-send days, using the rules above.

1. **Due today or overdue:** rows with status `sent` or `followed-up` whose follow_up is on or before today. Leave out rows whose next step is "mark cold", which go in section 5. For each, include:
   - the next channel
   - the follow-up draft from the drafts file, or a new one written in the user's voice (`<data_dir>/voice.md`, plus `/reach`'s draft defaults): shorter than the first message and with no guilt-tripping. You may add one new detail, but only from the row's notes, its evidence or the drafts file. Never make one up.
2. **Calls coming up:** `call-booked` rows from today through today + 3 days, each with a pointer to its `## Call prep` section. If there's no prep yet, say so and offer to write it.
3. **Drafted, not sent:** rows with status `drafted`. List the names only.
4. **Not contacted yet, strongest first:** up to 5 rows with no status at all (in the Claude Doc and local backends: "Not contacted" with no send or draft in the Log, so an empty Log or only notes like "Shortlisted"). Include every such row from tables of the user's own network, since a warm tie beats public evidence. Take them in the tracker's order, with the first table first, and give one line each on why they're worth it, or "no research yet, run /reach" if the row has nothing to go on. The user picks one, and you suggest `/reach <company>`. Network rows are still always included. Fill the rest of the 5 slots from the `## New candidates` table (added by /candidate-gen) before other tables. Show the spec and date that found each one, and list rows marked `Stale.` last.
5. **Going cold:** rows that are due and whose next step is "mark cold". Suggest marking them `cold`, or a warm intro through the config's `network`.

End with one line of counts by status. Keep the whole output to one screen.

## Rules

- Change only the rows the user mentioned. Never invent a reply or a send.
- If the tracker is malformed, show the problem and ask before rewriting it.
