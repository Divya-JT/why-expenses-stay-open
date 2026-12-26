"""label_v2: save Claude's v2 labels for one batch into data/labels/v2/<batch>.jsonl.

This script decides nothing. Claude re-reads each post under label_v2 and types,
for EVERY post, its blocks_settling answer plus any field that changes from v1:
  id|blocks|field=value;field=value
blocks: yes / no / - (not stated). Values use the same short codes as
the first version (reasons as numbers, "-" = not stated / none).
Fields not named keep Claude's v1 answer (read from the locked v1 file).
"relevant=no" also sets the other fields as rule 3 requires (mechanical).
New posts (never labelled in v1) use the full form with 16 parts:
  id|relevant|voice|group|role|step|main|second|speed|how|checked|workaround|need|blocks|confidence|quote
--fix replaces only the given ids (the one allowed retry).
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_labels import REASONS  # noqa: E402

REASON = {str(i + 1): r for i, r in enumerate(REASONS)}
CODES = {  # short codes
    "voice": {"own": "own experience", "adv": "advice to others", "gen": "general opinion"},
    "role": {"first": "paid first", "owes": "owes money", "both": "both"},
    "stuck_step": {"agreed": "agreed what to share", "recorded": "recorded",
                   "balance": "balance understood and trusted",
                   "asks": "someone asks or decides to pay", "paid": "paid",
                   "marked": "marked as settled", "smooth": "settled without trouble"},
    "speed": {"7d": "within 7 days", "more": "more than 7 days", "open": "still open"},
    "how_settled": {"app": "in app", "upi": "direct UPI", "cash": "cash",
                    "adj": "adjusted later", "not": "not settled"},
}

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "data/labels/locked/all_labels_v1_locked.jsonl"
V2 = ROOT / "data/labels/v2"
META = {"prompt_version": "label_v2", "model": "claude-opus-5-5", "date": date.today().isoformat()}
ORDER = ["id", "relevant", "voice", "group_type", "role", "stuck_step", "main_reason", "second_reason",
         "speed", "how_settled", "checked_or_doubted", "workaround", "unmet_need", "blocks_settling",
         "quote", "confidence"]
NS = "not stated"
v1 = {}
for l in LOCK.read_text(encoding="utf-8").splitlines():
    d = json.loads(l)
    v1[d["id"]] = {k: d[k] for k in ORDER if k in d}


def val(field, v):
    v = v.strip() if field != "quote" else v
    if field in ("main_reason", "second_reason"):
        if v == "-":
            return NS if field == "main_reason" else "none"
        return REASON.get(v, v)
    if field == "blocks_settling":
        return NS if v == "-" else v
    if field in ("quote", "confidence", "relevant", "id"):
        return v.strip()
    if v == "-":
        return NS
    return CODES.get(field, {}).get(v, v)


def parse(line):
    p = line.split("|")
    if len(p) >= 16:  # full form for a new post
        p = line.split("|", 15)
        names = ["id", "relevant", "voice", "group_type", "role", "stuck_step", "main_reason",
                 "second_reason", "speed", "how_settled", "checked_or_doubted", "workaround",
                 "unmet_need", "blocks_settling", "confidence", "quote"]
        lab = {n: val(n, x) for n, x in zip(names, p)}
    else:
        pid, blocks, changes = (line.split("|", 2) + [""])[:3]
        pid = pid.strip()
        lab = dict(v1[pid])
        lab["blocks_settling"] = val("blocks_settling", blocks)
        for ch in [c for c in changes.split(";") if c.strip()]:
            f, v = ch.split("=", 1)
            lab[f.strip()] = val(f.strip(), v)
    if lab["relevant"] == "no":
        for f in ["voice", "group_type", "role", "stuck_step", "main_reason", "speed", "how_settled",
                  "checked_or_doubted", "workaround", "unmet_need", "blocks_settling"]:
            lab[f] = NS
        lab["second_reason"], lab["quote"] = "none", ""
    if lab["main_reason"] == NS:
        lab["second_reason"] = "none"
    return {**{k: lab[k] for k in ORDER}, **META}


sys.stdin.reconfigure(encoding="utf-8")
batch, fix = sys.argv[1], "--fix" in sys.argv
V2.mkdir(exist_ok=True)
path = V2 / f"{batch}.jsonl"
new = [parse(l) for l in sys.stdin.read().splitlines() if l.strip()]
if fix:
    old = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    byid = {l["id"]: l for l in new}
    out = [byid.pop(l["id"], l) for l in old]
    if byid:
        raise SystemExit(f"ids not in batch: {list(byid)}")
else:
    if path.exists():
        raise SystemExit(f"{path.name} exists; use --fix")
    out = new
path.write_text("".join(json.dumps(l, ensure_ascii=False) + "\n" for l in out), encoding="utf-8")
print("saved v2", path.name, len(out), "labels", "(fix)" if fix else "")
