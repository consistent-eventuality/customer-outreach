# customer-outreach

Claude Code skills for customer discovery: founders, PMs, researchers, anyone who needs real conversations with the people who have a problem. Claude researches who to talk to and drafts messages in your voice. You send every message yourself, and Claude keeps the tracker current and nudges you about follow-ups.

It's built for about 20–50 careful conversations, not cold outreach at volume.

## Skills

| Skill | What it does |
|---|---|
| `/candidate-gen <spec>` | Runs a saved search spec (who to find, the time window, which sources), opens and re-checks every source, and adds the top candidates to the tracker so `/pipeline` lists them. Copy `templates/spec.md` to target something new. |
| `/reach <company>` | Finds public evidence of the problem, the 1–3 people closest to it, and the best channel for each (LinkedIn, X, email or a warm intro). Drafts a first message and a follow-up, then adds the people to the tracker. |
| `/pipeline` | Shows who's due for a follow-up today (with drafts ready to paste), upcoming calls, and conversations going cold. Also logs plain-language updates such as "sent dana on linkedin" or "sam replied, call thursday." |

## Principles

- **You send everything.** No LinkedIn or X automation. It breaks their terms and risks your account, and a handful of conversations doesn't need it.
- **Public information only.** Claude uses public profiles and company-published addresses, and never guesses personal emails.
- **Specific beats polished.** Name the exact post or job listing, keep messages to 3–4 sentences, and ask for advice rather than a sale.
- **Your data stays local.** The tracker, drafts and voice file live in your own `data_dir`, never in this repo.

## Setup

1. Install it as a plugin, or copy `skills/*` into `~/.claude/skills/`.
2. Run `/reach <company>` once. It asks for your config (background, problem, data folder) and writes `~/.customer-outreach/config.md`.
3. Optional: add `<data_dir>/voice.md` with a few messages you've actually sent and liked. Drafts will follow it.

The tracker is a markdown file by default. To use a Claude Doc as the master list instead, set `tracker: claude-doc <url>` in the config (see `skills/reach/tracker-backends.md`).

Files in your `data_dir`:
```
tracker.md          one row per person, when using the markdown tracker
drafts/<company>.md evidence, people, channels, drafts
voice.md            your style and example messages (optional)
```

## Limits

- Claude can't read your LinkedIn or X inbox, so you have to report replies there with `/pipeline`.
- Nudges appear when you run `/pipeline`. To get them on a schedule, point a scheduled task at the same tracker.
