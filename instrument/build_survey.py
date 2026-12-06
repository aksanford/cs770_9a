"""Rebuild the MedHelper survey in Qualtrics from scratch.

Every run wipes the target survey's questions and blocks and recreates them
from content.py, then rewrites the survey flow and publishes. Same idea as
study_llmpanel's update_qualtrics.py, but the whole survey is generated.

    python build_survey.py --dry-run   # write output/survey_plan.json, touch nothing
    python build_survey.py             # rebuild + publish the survey in qualtrics.api

qualtrics.api is a one-row CSV: api_token,datacenter,survey_id
(see qualtrics.api.example). It is gitignored.
"""

import argparse
import csv
import json
import os
import sys

import content as C

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")


# --- Question payload helpers -------------------------------------------------

def _base(tag, text, qtype, selector, sub=None):
    q = {
        "QuestionText": text,
        "DataExportTag": tag,
        "QuestionType": qtype,
        "Selector": selector,
        "Configuration": {"QuestionDescriptionOption": "UseText"},
        "Validation": {"Settings": {"ForceResponse": "OFF", "Type": "None"}},
    }
    if sub:
        q["SubSelector"] = sub
    return q


def text_q(tag, html):
    return _base(tag, html, "DB", "TB")


def required(q):
    q["Validation"]["Settings"]["ForceResponse"] = "ON"
    return q


def mc_q(tag, text, choices, horizontal=False, text_entry=()):
    q = _base(tag, text, "MC", "SAHR" if horizontal else "SAVR", "TX")
    q["Choices"] = {str(i + 1): {"Display": c} for i, c in enumerate(choices)}
    for i, c in enumerate(choices):
        if c in text_entry:
            q["Choices"][str(i + 1)]["TextEntry"] = "true"
    q["ChoiceOrder"] = [str(i + 1) for i in range(len(choices))]
    return required(q)


def matrix_q(tag, text, rows, scale, row_tags):
    q = _base(tag, text, "Matrix", "Likert", "SingleAnswer")
    q["Choices"] = {str(i + 1): {"Display": r} for i, r in enumerate(rows)}
    q["ChoiceOrder"] = [str(i + 1) for i in range(len(rows))]
    q["ChoiceDataExportTags"] = {str(i + 1): t for i, t in enumerate(row_tags)}
    q["Answers"] = {str(i + 1): {"Display": a} for i, a in enumerate(scale)}
    q["AnswerOrder"] = [str(i + 1) for i in range(len(scale))]
    q["Configuration"].update({"TextPosition": "inline", "RepeatHeaders": "none", "MobileFirst": True})
    return required(q)  # every row must be answered


def te_q(tag, text, multiline=True, optional=False):
    q = _base(tag, text, "TE", "ML" if multiline else "SL")
    return q if optional else required(q)


def show_if(q, *conds):
    """Display the question only when every condition holds.

    A condition is ("ed", field, value) for an embedded-data field,
    ("q", tag, choice) for "question <tag> had choice <choice> selected", or
    ("q_not", tag, choice) for "... not selected".
    Question references are resolved to QIDs when the survey is built.
    """
    q["_logic"] = list(conds)
    return q


def display_logic(conds, qids):
    exprs = {}
    for i, cond in enumerate(conds):
        if cond[0] == "ed":
            _, field, value = cond
            e = {"LogicType": "EmbeddedField", "LeftOperand": field, "Operator": "EqualTo",
                 "RightOperand": value, "Type": "Expression",
                 "Description": f"If {field} is equal to {value}"}
        else:
            kind, tag, choice = cond
            qid = qids[tag]
            loc = f"q://{qid}/SelectableChoice/{choice}"
            e = {"LogicType": "Question", "QuestionID": qid, "QuestionIsInLoop": "no",
                 "ChoiceLocator": loc, "Operator": "Selected" if kind == "q" else "NotSelected",
                 "QuestionIDFromLocator": qid, "LeftOperand": loc, "Type": "Expression",
                 "Description": f"If {tag} choice {choice} is {'' if kind == 'q' else 'not '}selected"}
        if i:
            e["Conjuction"] = "And"  # sic: Qualtrics' spelling
        exprs[str(i)] = e
    return {"0": {**exprs, "Type": "If"}, "Type": "BooleanExpression", "inPage": False}


def payload(q, qids):
    """The question as sent to Qualtrics: builder-only keys removed, logic resolved."""
    out = {k: v for k, v in q.items() if not k.startswith("_")}
    if q.get("_logic"):
        out["DisplayLogic"] = display_logic(q["_logic"], qids)
    return out


PAGE_BREAK = "PAGE_BREAK"


# --- Survey plan --------------------------------------------------------------
# A plan is an ordered list of blocks; each block is a name plus a list of
# question payloads and PAGE_BREAK markers. The flow references blocks by name.

BUBBLE_STYLE = "background:#e8f0fe;border-radius:12px;padding:12px 16px;margin:8px 0;"


def bubble(paras):
    """A MedHelper chat bubble; each paragraph on its own line."""
    body = "<br><br>".join(paras)
    return f'<div style="{BUBBLE_STYLE}"><b>MedHelper:</b> "{body}"</div>'


def scene_html(items):
    return "".join(html if kind == "text" else bubble(html) for kind, html in items)


def part_block(n):
    spec = C.PARTS[n]
    p = f"v{n}"
    at, future = spec["setting"]
    A, B = ("ed", f"cond_{p}", "A"), ("ed", f"cond_{p}", "B")
    reply1, reply2 = f"{p}_reply1", f"{p}_reply2"
    scene = spec["scene"]
    pr1, pr2, end = spec["prompt1"], spec["prompt2"], spec["closing"]

    rows = ([item.format(at=at, future=future) for item in C.ACCEPT_ITEMS]
            + C.TAIGHA_TRUST + C.TAIGHA_DISTRUST + [C.SATISFACTION_ITEM.format(at=at)])
    tags = ([f"{p}_accept{i + 1}" for i in range(len(C.ACCEPT_ITEMS))]
            + [f"{p}_trust{i + 1}" for i in range(len(C.TAIGHA_TRUST))]
            + [f"{p}_distrust{i + 1}" for i in range(len(C.TAIGHA_DISTRUST))]
            + [f"{p}_satisfaction"])

    els = []
    # Page 1: scene and prompt 1
    if scene.get("both"):
        els.append(text_q(f"{p}_scene", scene_html(scene["both"])))
    els += [
        show_if(text_q(f"{p}_prompt1_A", scene_html(scene.get("A", [])) + bubble(pr1["A"])), A),
        show_if(mc_q(reply1, C.REPLY_PROMPT, pr1["reply"]), A),
        show_if(text_q(f"{p}_prompt1_B", scene_html(scene.get("B", [])) + bubble(pr1["B"])), B),
        PAGE_BREAK,
        # Page 2: prompt 2 (in A, MedHelper first responds to the participant's answer)
        show_if(text_q(f"{p}_prompt2_A_yes", bubble(pr2["A_yes"])), A, ("q", reply1, 1)),
        show_if(text_q(f"{p}_prompt2_A_no", bubble(pr2["A_no"])), A, ("q_not", reply1, 1)),
        show_if(mc_q(reply2, C.REPLY_PROMPT, pr2["reply"]), A),
        show_if(text_q(f"{p}_prompt2_B", bubble(pr2["B"])), B),
        PAGE_BREAK,
        # Page 3: MedHelper's closing message (a page with nothing shown is skipped)
        show_if(text_q(f"{p}_closing_A_yes", bubble(end["A_yes"])), A, ("q", reply2, 1)),
        show_if(text_q(f"{p}_closing_A_no", bubble(end["A_no"])), A, ("q_not", reply2, 1)),
    ]
    if end.get("B"):
        els.append(show_if(text_q(f"{p}_closing_B", bubble(end["B"])), B))
    els += [
        PAGE_BREAK,
        # Page 4: ratings
        matrix_q(f"{p}_ratings", C.RATINGS_PROMPT.format(at=at), rows, C.AGREE_5, tags),
        te_q(f"{p}_open", C.OPEN_ENDED_QUESTION.format(at=at), optional=True),
    ]
    return {"name": f"part{n}", "elements": els}


def build_plan():
    blocks = [
        {"name": "consent", "default": True, "elements": [
            text_q("consent_info", C.CONSENT_TEXT),
            mc_q("consent", C.CONSENT_QUESTION, C.CONSENT_CHOICES),
        ]},
        {"name": "setup", "elements": [text_q("setup", C.SETUP_TEXT)]},
        *[part_block(n) for n in (1, 2, 3)],
        {"name": "closing", "elements": [
            *[mc_q(f"check_v{n}", C.PARTS[n]["check"], C.CHECK_CHOICES)
              for n in (1, 2, 3) if C.PARTS[n]["check"]],
            PAGE_BREAK,
            *[mc_q(f"demo_{tag}", text, choices,
                   text_entry=("Prefer to self-describe",))
              for tag, text, choices in C.DEMOGRAPHICS],
            te_q("demo_field", C.FIELD_QUESTION, multiline=False),
        ]},
    ]

    sequences = []
    for seq in C.SEQUENCES:
        fields = {"seq": seq}
        for n, cond in zip((1, 2, 3), seq):
            fields[f"cond_v{n}"] = cond
        sequences.append(fields)

    return {"blocks": blocks, "sequences": sequences}


# --- Flow -----------------------------------------------------------------------

class FlowIds:
    def __init__(self):
        self.n = 1

    def __call__(self):
        self.n += 1
        return f"FL_{self.n}"


def embedded(fid, fields):
    return {"Type": "EmbeddedData", "FlowID": fid(), "EmbeddedData": [
        {"Description": k, "Type": "Custom", "Field": k, "VariableType": "String",
         "DataVisibility": [], "AnalyzeText": False, "Value": v}
        for k, v in fields.items()]}


def end_if_selected(fid, qid, choice):
    loc = f"q://{qid}/SelectableChoice/{choice}"
    return {"Type": "Branch", "FlowID": fid(), "Description": f"End if {qid} = {choice}",
            "BranchLogic": {"0": {"0": {
                "LogicType": "Question", "QuestionID": qid, "QuestionIsInLoop": "no",
                "ChoiceLocator": loc, "Operator": "Selected", "QuestionIDFromLocator": qid,
                "LeftOperand": loc, "Type": "Expression", "Description": ""},
                "Type": "If"}, "Type": "BooleanExpression"},
            "Flow": [{"Type": "EndSurvey", "FlowID": fid()}]}


def build_flow(plan, block_ids, qids):
    fid = FlowIds()

    def blk(name):
        default = name == "consent"
        return {"Type": "Block" if default else "Standard", "ID": block_ids[name],
                "FlowID": fid(), "Autofill": []}

    def randomizer(field_sets):
        return {"Type": "BlockRandomizer", "FlowID": fid(), "SubSet": "1", "EvenPresentation": True,
                "Flow": [embedded(fid, f) for f in field_sets]}

    flow = [
        blk("consent"),
        end_if_selected(fid, qids["consent"], 2),   # did not agree
        randomizer(plan["sequences"]),
        blk("setup"), blk("part1"), blk("part2"), blk("part3"),
        blk("closing"),
    ]
    return {"FlowID": "FL_1", "Type": "Root", "Flow": flow, "Properties": {"Count": fid.n}}


# --- Codebook -------------------------------------------------------------------

def write_codebook(plan, path):
    rows = []
    for b in plan["blocks"]:
        for q in b["elements"]:
            if q == PAGE_BREAK or q["QuestionType"] == "DB":
                continue
            scale = q.get("Answers") or q.get("Choices") or {}
            scale_txt = "; ".join(f"{k}={v['Display']}" for k, v in scale.items())
            if q["QuestionType"] == "Matrix":
                for cid, tag in q["ChoiceDataExportTags"].items():
                    rows.append([tag, b["name"], q["Choices"][cid]["Display"], scale_txt])
            else:
                rows.append([q["DataExportTag"], b["name"], q["QuestionText"], scale_txt])
    for field, desc in [("seq", "consent sequence over the three parts, e.g. AAB (A = asks first, B = acts first)"),
                        ("cond_v1/2/3", "condition in each part; vN_reply1/vN_reply2 are answered only in A")]:
        rows.append([field, "embedded data", desc, ""])
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["variable", "block", "text", "values"])
        w.writerows(rows)


# --- Qualtrics API ----------------------------------------------------------------

class Qualtrics:
    def __init__(self, cfg_path):
        import requests
        self.requests = requests
        with open(cfg_path, newline="") as f:
            cfg = next(csv.DictReader(f))
        self.base = (f"https://{cfg['datacenter'].strip()}.qualtrics.com/API/v3/"
                     f"survey-definitions/{cfg['survey_id'].strip()}")
        self.headers = {"X-API-Token": cfg["api_token"].strip(), "Content-Type": "application/json"}

    def call(self, method, path="", **kw):
        r = self.requests.request(method, self.base + path, headers=self.headers, **kw)
        if not r.ok:
            sys.exit(f"{method} {path} failed ({r.status_code}): {r.text[:500]}")
        return r.json().get("result", {}) if r.text else {}

    def wipe(self):
        survey = self.call("GET")
        for qid in survey.get("Questions", {}):
            self.call("DELETE", f"/questions/{qid}")
        default_id = None
        for bid, b in survey.get("Blocks", {}).items():
            if b.get("Type") == "Default":
                default_id = bid
            elif b.get("Type") != "Trash":
                self.call("DELETE", f"/blocks/{bid}")
        print(f"Wiped {len(survey.get('Questions', {}))} questions.")
        return default_id

    END_MESSAGE_NAME = "CS770-9A end of survey"

    def set_end_message(self, html):
        """Show `html` as Qualtrics' end-of-survey message (shown after the response is recorded)."""
        host = self.base.split("/survey-definitions/")[0]
        lib = self.requests.get(f"{host}/whoami", headers=self.headers).json()["result"]["userId"]
        msgs = self.requests.get(f"{host}/libraries/{lib}/messages", headers=self.headers,
                                 params={"category": "endOfSurvey"}).json()["result"]["elements"]
        existing = [m for m in msgs if m.get("description") == self.END_MESSAGE_NAME]
        body = {"description": self.END_MESSAGE_NAME, "messages": {"en": html.strip()}}
        if existing:
            msg_id = existing[0]["id"]
            r = self.requests.put(f"{host}/libraries/{lib}/messages/{msg_id}", headers=self.headers, json=body)
        else:
            r = self.requests.post(f"{host}/libraries/{lib}/messages", headers=self.headers,
                                   json={**body, "category": "endOfSurvey"})
            msg_id = r.json().get("result", {}).get("id") if r.ok else None
        if not r.ok or not msg_id:
            sys.exit(f"end-of-survey message failed ({r.status_code}): {r.text[:300]}")
        opts = self.call("GET", "/options")
        opts.update({"SurveyTermination": "DisplayMessage", "EOSMessage": msg_id, "EOSMessageLibrary": lib})
        self.call("PUT", "/options", json=opts)
        print(f"Set end-of-survey message ({msg_id}).")

    def rebuild(self, plan):
        default_id = self.wipe()
        block_ids, qids = {}, {}
        for b in plan["blocks"]:
            if b.get("default"):
                bid = default_id
            else:
                bid = self.call("POST", "/blocks", json={"Type": "Standard", "Description": b["name"],
                                                         "BlockElements": []})["BlockID"]
            block_ids[b["name"]] = bid
            elements = []
            for q in b["elements"]:
                if q == PAGE_BREAK:
                    elements.append({"Type": "Page Break"})
                    continue
                qid = self.call("POST", "/questions", params={"blockId": bid},
                                json=payload(q, qids))["QuestionID"]
                qids[q["DataExportTag"]] = qid
                elements.append({"Type": "Question", "QuestionID": qid})
            self.call("PUT", f"/blocks/{bid}", json={
                "Type": "Default" if b.get("default") else "Standard",
                "Description": b["name"], "BlockElements": elements})
            print(f"Built block {b['name']} ({len([e for e in b['elements'] if e != PAGE_BREAK])} questions).")
        self.call("PUT", "/flow", json=build_flow(plan, block_ids, qids))
        print("Wrote survey flow.")
        self.set_end_message(C.DEBRIEF_TEXT)
        self.call("POST", "/versions", json={"Description": "build_survey.py rebuild", "Published": True})
        print("Published.")
        return qids


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="write the plan and codebook only")
    ap.add_argument("--config", default=os.path.join(HERE, "qualtrics.api"))
    args = ap.parse_args()

    os.makedirs(OUT, exist_ok=True)
    plan = build_plan()
    write_codebook(plan, os.path.join(OUT, "codebook.csv"))

    if args.dry_run:
        fake_ids = {b["name"]: f"BL_{b['name']}" for b in plan["blocks"]}
        fake_q = {q["DataExportTag"]: f"QID_{q['DataExportTag']}" for b in plan["blocks"]
                  for q in b["elements"] if q != PAGE_BREAK}
        resolved = [{**b, "elements": [e if e == PAGE_BREAK else payload(e, fake_q) for e in b["elements"]]}
                    for b in plan["blocks"]]
        with open(os.path.join(OUT, "survey_plan.json"), "w") as f:
            json.dump({**plan, "blocks": resolved, "flow": build_flow(plan, fake_ids, fake_q)}, f, indent=2)
        print("Dry run: wrote output/survey_plan.json and output/codebook.csv")
        return

    if not os.path.exists(args.config):
        sys.exit(f"Missing {args.config}; copy qualtrics.api.example and fill it in.")
    qids = Qualtrics(args.config).rebuild(plan)
    with open(os.path.join(OUT, "question_ids.json"), "w") as f:
        json.dump(qids, f, indent=2)
    print("Saved output/question_ids.json")


if __name__ == "__main__":
    main()
