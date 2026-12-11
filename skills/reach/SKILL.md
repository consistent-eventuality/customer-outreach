---
name: reach
description: Research a company for customer discovery outreach. Finds the public evidence of the problem, the 1-3 people who feel it most, the best channel to reach each one, and drafts short messages in the user's voice, then adds them to the outreach tracker. Use when the user says "reach <company>", "who should I talk to at X", or "draft outreach for X".
---

# reach

The user is doing customer discovery. They want conversations, not sales. You research and draft; **the user sends every message themselves.** Never send, post, connect or contact anyone.

Input: a company name or domain, plus optional context (why it's a target, a link to the post that flagged it).

## 0. Load setup

1. Read the config at `~/.customer-outreach/config.md`. If it's missing, ask the user for the four fields in `templates/config.md` (in this plugin), write the file, then continue.
2. Read the tracker named by the config's `tracker` line. See `tracker-backends.md` next to this file. With no `tracker` line, use `<data_dir>/tracker.md`, creating it from `templates/tracker.md` if it's missing.
   Also read `<data_dir>/voice.md` if it's present.
3. Read the config's `network` (the people, employers, investors and communities the user actually knows) and `linkedin` (connected people, InMail yes or no). If either is missing, assume no ties, no connections and no InMail, and say so in the report.
4. If the company or person is already in the tracker or in voice.md's approved messages, show what's there. Update the existing row rather than adding a duplicate, and fix anything wrong in it, such as a banned address. If the row is in the `## New candidates` table (from /candidate-gen), move it to the end of the first table after New candidates that has the standard columns when you save (on the claude-doc backend, leave it in place and only update its cells). Keep its `Lane:` prefix, replace the `Found ...` note with the drafted entry, and add `(via <spec>)` so you can see later which spec found it. If there's no standard table after New candidates, create one titled `## Companies`.

## 1. Evidence of the problem

Find the public signal that this company has the problem named in the config's `problem`:
- founder or employee posts and threads
- job listings
- changelogs and pricing changes
- talks and podcasts

For each signal, record the quote, a link and the date. Open each link to confirm it says what you claim. If you find nothing, say so and stop, since it isn't worth a message.

**Is it in scope?** If the company doesn't match the config's `problem` (for example, it has the pain but isn't an AI company), say so in the first line of the report and let the user decide.

**Is the company still alive?** Fetch the homepage. If it's down or there's a wind-down notice, say so at the top of the report. Then either stop, or reframe the outreach as a look-back conversation ("how it played out"), noting that there's no buyer.

**Sources that work** (sites that render in the browser or block fetches waste time):
- **Ashby:** `https://api.ashbyhq.com/posting-api/job-board/<slug>`
- **Greenhouse:** `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs?content=true`
- **Lever:** `https://api.lever.co/v0/postings/<slug>`
- **Hacker News:** `https://hn.algolia.com/api/v1/search?query=...`
- **GitHub:** the GitHub API
- **Wayback:** `https://archive.org/wayback/available?url=...` and the CDX API, for past pricing pages and archived letters. Pricing-page history is often the best signal.
- **When sources disagree** (say $5 vs $10), use dated archive snapshots to explain the change. Don't pick one.

## 2. People

Find 1–3 people. Rank them by how close they are to the pain today:
1. The owner of the problem, such as the hiring manager for a role that fixes it or the person who posted about it.
2. A founder or exec, if the company is small.
3. Others, such as the person who'll be hired.

For each person, give their name, title, why they're on the list, and public profile links. Mark anything you couldn't confirm.

**The hiring manager is often named only by title.** Before giving up on a name, try:
- the job listing's own text
- old docs, careers or "founding engineer" pages (current site and Wayback)
- founder interviews and podcasts
- the company blog and changelog
- search for "<company> head of engineering"

If you still don't have a name, keep a row with "[name]" and tell the user where to look, for example the People tab on the company's LinkedIn page.

**Privacy:** use public profiles only. Never guess or look up personal emails. You may use:
- a company address the company publishes on its own site
- a work address the person published themselves, for example in an HN comment or on their own site. Cite where you found it.
- a work email the user finds with their own tool

## 3. Channel per person

For each person, check where they're actually active and when they last posted. X often returns 402 and LinkedIn 999 to fetches. When that happens, mark activity "unknown" and move on; don't guess.

Then pick the channel using these rules:
- **LinkedIn:**
  - if they're connected to the user, use a direct message
  - if the user has InMail, use that
  - otherwise, send a connection request with a note of 300 characters or fewer
- **X:**
  - if they post often and their DMs may be open, use a DM
  - if their DMs are likely closed, reply publicly to their post first
- **Email:** if a work address is public. If the person publishes an address at a different company of theirs (such as a consulting firm), you may use it, but flag it.
- **Hacker News:** HN has no DMs. If HN is where they're most active, a reply on their recent comment thread is a valid channel, but only if the reply adds something to the thread.
- **Warm intro:** suggest only paths through the config's `network`, meaning people the user actually knows. Listing the target's investors is useful context, but it isn't a warm path unless the user knows someone there. Say which it is.
- **Never use:**
  - security@ addresses, which are for vulnerability reports
  - jobs@ addresses, which put the user in the candidate pile
  - support@ addresses, unless the company says to use them for partnerships

Give each person a channel order, for example "LinkedIn, then X after 5 days, then a warm intro."

## 4. Drafts

Follow `voice.md` if it exists. The defaults below still apply underneath it, and voice.md wins wherever they conflict:
- **Length:** 3–4 sentences, and the connection note fits in 300 characters.
- **Opening:** the user's credibility line from `background`, then the specific signal, named precisely (say "your AI fraud & abuse job listing," not "your post").
- **The ask:** 15 minutes to hear what they're running into. Say "not selling anything" if that's true for the user.
- **Give something back:** offer to share what the user is hearing from other companies.
- **Never:**
  - flattery, em dashes, "I hope this finds you well," or exclamation points
  - "I'd love to pick your brain"
  - polished, AI-sounding phrasing
- **Spelling:** capitalize correctly, keep it casual, and don't overstate claims.

Write two drafts for each person:
1. the first message on channel 1
2. a follow-up on channel 2, used if there's no reply. Keep it shorter than the first, mention the earlier message in a few words ("emailed last week"), and add one new specific detail.

## 5. Save

1. Write the evidence, the people, the channels and the drafts to `<data_dir>/drafts/<company-slug>.md`.
2. Add the company to the tracker as "drafted." `tracker-backends.md` has the format for each backend.

## 6. Report

Keep the report short. Cover:
- who to contact and why, one line each
- the first draft, ready to paste
- the warm intro path, if there is one
- anything unconfirmed

Link to the drafts file. Don't repeat everything in it.

## Rules

- Verify every fact you state and link it. Mark anything from memory or search snippets as "unverified".
- Ask before creating accounts, paying for anything, or using the user's API keys or paid tools.
