#!/usr/bin/env python3
"""Render the local outreach tracker (markdown) to a read-only HTML snapshot page.

Usage: python3 render_snapshot.py <tracker.md> <out.html>

Deterministic: the same tracker.md always produces the same HTML (apart from the
snapshot date). Handles the markdown subset the tracker uses: headings, paragraphs,
pipe tables, bullet/numbered lists, links, bold, italic and <br>.
It also sets the "Last snapshot:" line at the top of tracker.md to today.
"""
import datetime
import html
import re
import sys

STATUSES = {
    "Not contacted": "s-none",
    "Contacted": "s-sent",
    "Replied": "s-replied",
    "Interviewed": "s-done",
    "Not a fit": "s-nofit",
}


def inline(text):
    text = text.replace("\\|", "\x00")
    parts = re.split(r"(<br>)", text)
    out = []
    for p in parts:
        if p == "<br>":
            out.append("<br>")
            continue
        s = html.escape(p, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                   lambda m: f'<a href="{html.escape(m.group(2))}" target="_blank" rel="noopener">{m.group(1)}</a>', s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<em>\1</em>", s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        out.append(s)
    return "".join(out).replace("\x00", "|")


def split_row(line):
    line = line.strip().replace("\\|", "\x00")
    cells = [c.strip().replace("\x00", "\\|") for c in line.strip("|").split("|")]
    return cells


def cell_html(c, tag):
    key = c.strip()
    if tag == "td" and key in STATUSES:
        return f'<td><span class="pill {STATUSES[key]}">{html.escape(key)}</span></td>'
    return f"<{tag}>{inline(c)}</{tag}>"


def render(md):
    lines = md.split("\n")
    out, i, title = [], 0, "Outreach Tracker"
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.startswith("<!--"):
            if line.startswith("<!--"):
                while "-->" not in lines[i]:
                    i += 1
            i += 1
            continue
        m = re.match(r"(#{1,6}) (.*)", line)
        if m:
            level = len(m.group(1))
            if level == 1:
                title = m.group(2).strip()
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append(lines[i])
                i += 1
            head = split_row(rows[0])
            body = [split_row(r) for r in rows[2:]]
            t = ['<div class="scroll"><table>', "<thead><tr>"]
            t += [cell_html(c, "th") for c in head]
            t.append("</tr></thead><tbody>")
            for r in body:
                t.append("<tr>" + "".join(cell_html(c, "td") for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            continue
        if re.match(r"\s*(- |\d+\. )", line):
            items = []
            while i < len(lines) and lines[i].strip() and (re.match(r"\s*(- |\d+\. )", lines[i]) or lines[i].startswith("  ")):
                lm = re.match(r"(\s*)(- |\d+\. )(.*)", lines[i])
                if lm:
                    items.append([len(lm.group(1)), lm.group(2).strip() != "-", lm.group(3)])
                elif items:
                    items[-1][2] += "<br>" + lines[i].strip()
                i += 1
            out.append(render_list(items))
            continue
        para = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#|\||\s*- |\s*\d+\. )", lines[i]):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return title, "\n".join(out)


def render_list(items):
    html_out, stack = [], []
    for indent, ordered, text in items:
        while stack and stack[-1][0] > indent:
            html_out.append("</li></ol>" if stack.pop()[1] else "</li></ul>")
        if not stack or stack[-1][0] < indent:
            html_out.append("<ol>" if ordered else "<ul>")
            stack.append((indent, ordered))
        else:
            html_out.append("</li>")
        html_out.append(f"<li>{inline(text)}")
    while stack:
        html_out.append("</li></ol>" if stack.pop()[1] else "</li></ul>")
    return "".join(html_out)


CSS = """
:root{--bg:#f7f8fa;--surface:#ffffff;--fg:#1b1f27;--muted:#5d6675;--line:#dfe3ea;--accent:#2f5bd3;
--none-bg:#eef0f3;--none-fg:#4a5260;--sent-bg:#e3ecfd;--sent-fg:#1f4bb5;--rep-bg:#fdf1d8;--rep-fg:#8a5a00;
--done-bg:#e1f3e4;--done-fg:#1e6b33;--nofit-bg:#f6e4e4;--nofit-fg:#8f2a2a;
--sans:"Inter",system-ui,-apple-system,sans-serif;--head:"Space Grotesk","Inter",system-ui,sans-serif}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){--bg:#12151b;--surface:#1a1e26;--fg:#e6e9ef;--muted:#9aa3b2;--line:#2c323d;--accent:#8fb0ff;
--none-bg:#262b35;--none-fg:#b3bac6;--sent-bg:#1d2d52;--sent-fg:#a9c2ff;--rep-bg:#3d3015;--rep-fg:#f2cc7a;--done-bg:#183823;--done-fg:#9edcae;--nofit-bg:#3e1f22;--nofit-fg:#f0a8a8;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#12151b;--surface:#1a1e26;--fg:#e6e9ef;--muted:#9aa3b2;--line:#2c323d;--accent:#8fb0ff;
--none-bg:#262b35;--none-fg:#b3bac6;--sent-bg:#1d2d52;--sent-fg:#a9c2ff;--rep-bg:#3d3015;--rep-fg:#f2cc7a;--done-bg:#183823;--done-fg:#9edcae;--nofit-bg:#3e1f22;--nofit-fg:#f0a8a8;color-scheme:dark}
body{background:var(--bg);color:var(--fg);font-family:var(--sans);font-size:14px;line-height:1.5}
main{max-width:1400px;margin:0 auto;padding-block:24px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px))}
h1,h2,h3{font-family:var(--head);text-wrap:balance;line-height:1.2}
h1{font-size:28px;margin:0 0 4px}
h2{font-size:19px;margin:36px 0 8px;padding-top:12px;border-top:1px solid var(--line)}
p,li{max-width:80ch}
p{margin:8px 0}
.stamp{color:var(--muted);font-size:13px;margin-bottom:20px}
a{color:var(--accent)}
a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
code{font-size:12px}
.scroll{overflow-x:auto;margin:12px 0;border:1px solid var(--line);border-radius:6px;background:var(--surface)}
table{border-collapse:collapse;width:100%;font-size:13px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line);min-width:110px}
th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);font-weight:600;background:var(--bg)}
tr:last-child td{border-bottom:0}
td:first-child{font-weight:600}
.pill{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;font-weight:600;white-space:nowrap}
.s-none{background:var(--none-bg);color:var(--none-fg)}
.s-sent{background:var(--sent-bg);color:var(--sent-fg)}
.s-replied{background:var(--rep-bg);color:var(--rep-fg)}
.s-done{background:var(--done-bg);color:var(--done-fg)}
.s-nofit{background:var(--nofit-bg);color:var(--nofit-fg)}
"""


def main():
    src, dst = sys.argv[1], sys.argv[2]
    md = open(src).read()
    today = datetime.date.today()
    title, body = render(md)
    stamp = f"Read-only snapshot, synced {today:%b} {today.day}, {today.year}. Edits here are not saved; the source of truth is the local tracker.md."
    body = body.replace("</h1>", f'</h1>\n<p class="stamp">{stamp}</p>', 1)
    page = (f"<title>{html.escape(title)}</title>\n"
            '<meta name="claude:viewport-fit-sides" content="cover">\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@600&display=swap">\n'
            f"<style>{CSS}</style>\n<main>\n{body}\n</main>\n")
    open(dst, "w").write(page)
    new_md, n = re.subn(r"Last snapshot: .*?(\s*-->)", f"Last snapshot: {today.isoformat()}\\1", md, count=1)
    if n:
        open(src, "w").write(new_md)
    print(f"wrote {dst} ({len(page)} bytes), title: {title}")


if __name__ == "__main__":
    main()
