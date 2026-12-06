"""Render the survey (same plan build_survey.py uploads) to a PDF.

    python make_pdf.py                           # full instrument: every condition and branch
    python make_pdf.py --sequence ABA            # one participant who says Yes to every request
    python make_pdf.py --sequence ABA --decline  # ... who says No to every request

Writes output/survey_instrument.pdf (or output/survey_<SEQ>_<yes|no>.pdf).
Needs Playwright's Chromium (python -m playwright install chromium if missing).
"""

import argparse
import html
import os

import content as C
from build_survey import OUT, PAGE_BREAK, build_plan

CSS = """
body { font-family: Georgia, serif; font-size: 10.5pt; line-height: 1.4; color: #222; margin: 0; }
h1 { font-size: 18pt; margin: 0 0 4px; }
h2 { font-size: 13pt; border-bottom: 2px solid #9b0000; padding-bottom: 3px; margin: 22px 0 10px; }
.sub { color: #666; margin-bottom: 14px; }
.q { margin: 10px 0 14px; break-inside: avoid; }
.tag { font-family: monospace; font-size: 8pt; color: #9b0000; }
.choices { margin: 4px 0 0 18px; }
.choices.h { display: flex; flex-wrap: wrap; gap: 4px 16px; }
.opt::before { content: "\\25CB  "; }
table { border-collapse: collapse; width: 100%; font-size: 9pt; margin-top: 4px; }
th, td { border: 1px solid #ccc; padding: 3px 4px; text-align: center; }
td.row { text-align: left; width: 38%; }
.box { border: 1px solid #999; height: 48px; margin-top: 4px; }
.box.sl { height: 20px; }
.pb { border-top: 1px dashed #bbb; color: #aaa; font-size: 8pt; text-align: center; margin: 12px 0; }
.bubble { font-weight: normal; background: #e8f0fe; border-radius: 10px; padding: 8px 12px; margin: 6px 0; }
.cond { font-family: sans-serif; font-size: 8pt; font-weight: bold; color: #555; }
.note { background: #f6f6f6; border-left: 3px solid #9b0000; padding: 6px 10px; font-size: 9.5pt; }
"""


def describe(cond):
    kind, a, b = cond
    if kind == "ed":
        return f"{a} = {b}"
    return f"{a} {'=' if kind == 'q' else '≠'} {b}"


def render_q(q, show_tags):
    tag = q["DataExportTag"]
    if show_tags and q.get("_logic"):
        tag += "  (shown only if " + " and ".join(describe(c) for c in q["_logic"]) + ")"
    tag = f'<div class="tag">{html.escape(tag)}</div>' if show_tags else ""
    text = q["QuestionText"]
    t = q["QuestionType"]
    if t == "DB":
        return f'<div class="q">{tag}{text}</div>'
    if t == "MC":
        horiz = q["Selector"] == "SAHR"
        opts = "".join(f'<span class="opt">{html.escape(c["Display"])}</span>'
                       + ("" if horiz else "<br>") for c in q["Choices"].values())
        return f'<div class="q">{tag}<b>{text}</b><div class="choices{" h" if horiz else ""}">{opts}</div></div>'
    if t == "Matrix":
        head = "".join(f"<th>{html.escape(a['Display'])}</th>" for a in q["Answers"].values())
        rows = "".join(
            f'<tr><td class="row">{html.escape(c["Display"])}'
            + (f' <span class="tag">{html.escape(q["ChoiceDataExportTags"][k])}</span>' if show_tags else "")
            + "</td>" + "<td>&#9675;</td>" * len(q["Answers"]) + "</tr>"
            for k, c in q["Choices"].items())
        return f'<div class="q">{tag}<b>{text}</b><table><tr><th></th>{head}</tr>{rows}</table></div>'
    if t == "TE":
        return f'<div class="q">{tag}<b>{text}</b><div class="box{" sl" if q["Selector"] == "SL" else ""}"></div></div>'
    raise ValueError(f"unhandled question type {t}")


FLOW_NOTE = f"""
<div class="note"><b>Survey flow.</b> Consent ("no" ends the survey) &rarr; random, evenly presented
assignment to one of six consent sequences ({", ".join(C.SEQUENCES)}), one condition per part &rarr;
role-play setup &rarr; one clinic visit in three parts (check-in, exam, follow-up), each with two MedHelper
prompts &rarr; ratings after each part &rarr; manipulation checks &rarr; demographics &rarr; end-of-survey message (thank-you and contact).
In condition A, MedHelper asks and the participant answers yes/no (<code>vN_reply1</code>,
<code>vN_reply2</code>); MedHelper's next message depends on the answer. In B, MedHelper reports it already acted and the participant clicks Next. Pages where nothing
is shown are skipped. Every question is required except the optional comment boxes.</div>
"""

TITLES = {"consent": "Consent", "setup": "Role-play setup", "closing": "Closing questions",
          "debrief": "Debrief", **{f"part{n}": f"Part {n}: {s['name']}" for n, s in C.PARTS.items()}}


def shown(q, sequence, answer):
    """Apply display logic for one participant: their sequence, answering `answer` (1=yes, 2=no)."""
    for kind, a, b in q.get("_logic", []):
        if kind == "ed" and sequence[int(a[-1]) - 1] != b:
            return False
        if kind == "q" and answer != b:
            return False
        if kind == "q_not" and answer == b:
            return False
    return True


def render(sequence=None, answer=1):
    plan = build_plan()
    instrument = sequence is None
    if instrument:
        sub = "Full instrument: every condition and branch shown"
    else:
        sub = f"Participant view: sequence {sequence}, answering {'Yes' if answer == 1 else 'No'} to every request"
    parts = [f"<h1>Ask First or Act First? MedHelper Survey</h1><div class='sub'>CS 770 &middot; Pod 9A "
             f"&middot; {sub}</div>"]
    if instrument:
        parts.append(FLOW_NOTE)
    for b in plan["blocks"]:
        parts.append(f"<h2>{TITLES.get(b['name'], b['name'])}</h2>")
        for q in b["elements"]:
            if q == PAGE_BREAK:
                parts.append('<div class="pb">page break</div>')
            elif sequence and not shown(q, sequence, answer):
                continue
            else:
                parts.append(render_q(q, show_tags=instrument))
    parts.append(f"<h2>End of survey message</h2><div class='q'>{C.DEBRIEF_TEXT}</div>")
    return f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(parts)}</body></html>"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sequence", choices=C.SEQUENCES, help="render one participant's version")
    ap.add_argument("--decline", action="store_true", help="with --sequence: answer No to every request")
    ap.add_argument("--html", action="store_true", help="also keep the intermediate HTML")
    args = ap.parse_args()

    doc = render(args.sequence, 2 if args.decline else 1)
    name = f"survey_{args.sequence}_{'no' if args.decline else 'yes'}" if args.sequence else "survey_instrument"
    os.makedirs(OUT, exist_ok=True)
    pdf_path = os.path.join(OUT, f"{name}.pdf")
    if args.html:
        with open(os.path.join(OUT, f"{name}.html"), "w") as f:
            f.write(doc)

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(doc, wait_until="load")
        page.pdf(path=pdf_path, format="Letter", print_background=True,
                 margin={"top": "0.7in", "bottom": "0.7in", "left": "0.8in", "right": "0.8in"},
                 display_header_footer=True, header_template="<span></span>",
                 footer_template='<div style="font-size:8pt;width:100%;text-align:center;color:#888;">'
                                 '<span class="pageNumber"></span> / <span class="totalPages"></span></div>')
        browser.close()
    print(f"Wrote {os.path.relpath(pdf_path, os.path.dirname(OUT))}")


if __name__ == "__main__":
    main()
