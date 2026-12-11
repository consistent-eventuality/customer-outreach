# Tracker backends

The config's `tracker` line picks where the master list lives. Read the matching section.

## `markdown` (default)

`<data_dir>/tracker.md`, one row per person, using the columns in `templates/tracker.md`.

## `local <snapshot-url>`

`<data_dir>/tracker.md` is the source of truth. It uses the same layout as `claude-doc` below: one row per company, the same columns, the same Writing and Reading rules. The Outreach column is plain text (Not contacted · Contacted · Replied · Interviewed · Not a fit).

- **Updates:** find the row with grep, then change only that row's cells with Edit. Never read or write the snapshot to make an update.
- **Snapshot:** `<snapshot-url>` is a read-only page for viewing on other devices. Refresh it when the user says "sync", or offer to when the `Last snapshot:` date at the top of tracker.md is more than 7 days old. To refresh, without reading or retyping the tracker:
  1. Run `python3 render_snapshot.py <data_dir>/tracker.md <data_dir>/snapshot/tracker.html` (the script is next to this file). It also sets `Last snapshot:` to today.
  2. Publish that HTML file with the Artifact tool, passing `<snapshot-url>` as `url` so the link stays the same. The tool reads the file from disk.

## `claude-doc <url>`

A Claude Doc is the master list, so research and status live together and the user can see them on any device. Use the Claude Docs tools: load the docs skill or guide first, then read the doc by its link. If the docs tools aren't available, say so and offer the markdown tracker instead.

### Layout

There is one row per company, in tables with these columns:

**Company | Who | Contact | What happened | Evidence | Outreach | Log**

- **Who:** one entry per person, separated by "; ". Each entry is "Name, role".
- **Contact:** the channels, separated by "; ", in channel order.
- **Outreach:** a dropdown: Not contacted · Contacted · Replied · Interviewed · Not a fit.
- **What happened:** a one-line summary of the pain, in plain words.
- **Evidence:** the link to the source, plus its month and year.
- **Log:** one entry per event, separated by "; ". After the last event, a period, then the next step written as `Follow up <Mon D>: <channel>`.
  - Example: `LinkedIn note Dec 4; contact form Dec 7. Follow up Dec 12: public X reply`
  - Dates have no year. Read each one as the nearest such date to today.

### Writing (status → doc)

| Event | Outreach | Log |
|---|---|---|
| drafted | Not contacted | `Drafted <Mon D>, see drafts/<company-slug>.md`. Keep a leading `Lane: <lane>.` if the Log has one, and replace a /candidate-gen `Found ...` note |
| sent, or followed up | Contacted | append `<channel> <Mon D>`, then set `Follow up <Mon D>: <next channel>`, with the date moved to a send day (see pipeline's "Follow-up dates land on send days") |
| replied | Replied | append `replied <Mon D>`, and remove the follow-up |
| call booked | Replied | append `call booked for <Mon D>` |
| call done | Interviewed | append the one-line takeaway |
| said no, skipped or gone cold | Not a fit | append the reason, or `cold <Mon D>` |

The doc has no notes column. Put caveats such as "send date assumed today" in the chat instead.

### Reading (doc → daily view)

| Doc shows | Daily-view bucket |
|---|---|
| Contacted, and `Follow up <date>` is on or before today | Due. If the follow-up says `mark cold`, it goes in Going cold instead |
| Replied, and the last `Follow up <date>` in the Log is on or before today (a reconnect they asked for, like "catch up in January") | Due |
| Replied, with `call booked for <date>` from today through today + 3 | Calls coming up |
| Not contacted, with `Drafted` in the Log (it may follow `Lane: <lane>.`) | Drafted, not sent |
| Not contacted, and the Log has no send or draft (empty, or notes like "Shortlisted") | Not contacted yet |

### Tool mechanics

These were learned in testing:
- **Reads and guards:** read the table first. Every whole-block replace needs both `ifHash` (the block's `h`) and `ifRev` (the `rev` of the read that showed it).
- **Changing a dropdown:** replace the paragraph that holds it with a dropdown chip for the same enum and the new index. The cell's paragraph gets a new id, so later edits must use the ids from the write's ack. Re-read before editing on a later turn.
- **Creating a new tracker doc:**
  1. Create the doc with a title and a placeholder block.
  2. In a second batch, create the Outreach enum and the table together.
  A dropdown in the same call that creates the doc gets refused with `unresolved_lid`.
- **Adding a company:** put it in a new row at the end of the first table after `## New candidates` that has the standard columns above (New candidates belongs to /candidate-gen). If the company already has a row in any table, update that row instead.
- **Scope:** change only the cells of the rows you're updating.
- **Write directly:** these are the user's own tracker updates, so write them as edits, not suggestions.
