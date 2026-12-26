"""Milestone 6: check one batch of Claude's labels.

Usage:  python src/check_labels.py <batch name> <attempt> [v2]
        e.g. python src/check_labels.py batch_01 1
With "v2": reads data/labels/v2/<batch>.jsonl, applies the label_v2 rules
(field blocks_settling; main_reason may be "not stated" for relevant posts)
and logs failures to data/results/m6_check_failures_v2.csv.

Reads data/labels/<batch>_posts.csv (the posts) and data/labels/<batch>.jsonl
(the labels). Checks:
  - every post in the batch has exactly one label (no missing, extra or duplicate)
  - the quote is found word for word in the post (and is 25 words at most)
  - every answer is on the allowed list
  - the answers make sense together
Every failure is appended to data/results/m6_check_failures.csv.
This script never edits posts or labels.
"""
import json
import sys
from datetime import date
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "data" / "labels"
FAIL_LOG = ROOT / "data" / "results" / "m6_check_failures.csv"

REASONS = [
    "1 Paid plan blocks recording", "2 Paid outside the app",
    "3 Balance confusing or doubted", "4 Only the whole balance can be settled",
    "5 Awkward to ask", "6 Ower keeps postponing", "7 Small amounts: count or let go",
    "8 Pay your own share now", "9 Taking turns, evening out",
    "10 Same person always pays", "11 No agreement on what is shared or how to split",
    "12 Adding people or expenses takes effort", "13 App does the math, so it settles",
    "14 Other",
]
NS = "not stated"
ALLOWED = {
    "relevant": ["yes", "no"],
    "voice": ["own experience", "advice to others", "general opinion", NS],
    "group_type": ["flatmates", "trip", "friends", "couple", "colleagues", "family", "other", NS],
    "role": ["paid first", "owes money", "both", NS],
    "stuck_step": ["agreed what to share", "recorded", "balance understood and trusted",
                   "someone asks or decides to pay", "paid", "marked as settled",
                   "settled without trouble", NS],
    "main_reason": REASONS + [NS],
    "second_reason": REASONS + ["none"],
    "speed": ["within 7 days", "more than 7 days", "still open", NS],
    "how_settled": ["in app", "direct UPI", "cash", "adjusted later", "not settled", NS],
    "confidence": ["high", "medium", "low"],
}
PHRASES = ["checked_or_doubted", "workaround", "unmet_need"]
FIELDS = ["id", "relevant", "voice", "group_type", "role", "stuck_step", "main_reason",
          "second_reason", "speed", "how_settled", "checked_or_doubted", "workaround",
          "unmet_need", "quote", "confidence"]
META = ["prompt_version", "model", "date"]
FIELDS_V2 = FIELDS[:13] + ["blocks_settling"] + FIELDS[13:]
BLOCKS = ["yes", "no", NS]


def problems(lab, text):
    v2 = lab.get("prompt_version") == "label_v2"
    fields = FIELDS_V2 if v2 else FIELDS
    out = []
    missing = [f for f in fields + META if f not in lab]
    extra = [f for f in lab if f not in fields + META]
    if missing:
        out.append("missing fields: " + ", ".join(missing))
    if extra:
        out.append("unknown fields: " + ", ".join(extra))
    if missing:
        return out
    for f, ok in ALLOWED.items():
        if lab[f] not in ok:
            out.append(f"{f} not allowed: {lab[f]!r}")
    for f in PHRASES:
        v = lab[f]
        if not isinstance(v, str) or not v.strip():
            out.append(f"{f} empty")
        elif len(v.split()) > 15:
            out.append(f"{f} longer than 15 words")
    q = lab["quote"]
    if v2:
        b = lab["blocks_settling"]
        if b not in BLOCKS:
            out.append(f"blocks_settling not allowed: {b!r}")
        if lab["relevant"] == "no" and b != NS:
            out.append("relevant=no but blocks_settling is not 'not stated'")
        if b == "yes" and lab["stuck_step"] == "settled without trouble":
            out.append("blocks_settling yes + settled without trouble")
        if b == "no" and (lab["speed"] == "still open" or lab["how_settled"] == "not settled"):
            out.append("blocks_settling no + still open / not settled")
        if lab["main_reason"] == NS and lab["second_reason"] != "none":
            out.append("main_reason not stated but second_reason given")
    if lab["relevant"] == "no":
        for f in ["voice", "group_type", "role", "stuck_step", "main_reason", "speed",
                  "how_settled"] + PHRASES:
            if lab[f] != NS:
                out.append(f"relevant=no but {f} is {lab[f]!r}")
        if lab["second_reason"] != "none":
            out.append("relevant=no but second_reason is not none")
        if q != "":
            out.append("relevant=no but quote given")
    else:
        if lab["main_reason"] == NS and not v2:
            out.append("relevant=yes but main_reason not stated")
        if not q:
            out.append("relevant=yes but quote empty")
    if q:
        if q not in text:
            out.append("quote not found word for word in post")
        if len(q.split()) > 25:
            out.append("quote longer than 25 words")
    # answers that cannot go together
    sp, st, hs = lab["speed"], lab["stuck_step"], lab["how_settled"]
    if sp == "still open" and st == "settled without trouble":
        out.append("still open + settled without trouble")
    if sp == "still open" and hs not in ("not settled", NS):
        out.append(f"still open + how_settled {hs!r}")
    if hs == "not settled" and sp in ("within 7 days", "more than 7 days"):
        out.append(f"not settled + speed {sp!r}")
    if hs == "not settled" and st == "settled without trouble":
        out.append("not settled + settled without trouble")
    if st == "settled without trouble" and sp == "more than 7 days":
        out.append("settled without trouble + more than 7 days")
    if lab["second_reason"] == lab["main_reason"]:
        out.append("second_reason same as main_reason")
    return out


def main():
    batch, attempt = sys.argv[1], int(sys.argv[2])
    global FAIL_LOG
    lab_dir = LAB
    if len(sys.argv) > 3 and sys.argv[3] == "v2":
        lab_dir = LAB / "v2"
        FAIL_LOG = FAIL_LOG.with_name("m6_check_failures_v2.csv")
    posts_file = LAB / f"{batch}_posts.csv"
    if not posts_file.exists():
        posts_file = lab_dir / f"{batch}_posts.csv"
    posts = pd.read_csv(posts_file, dtype=str).fillna("")
    texts = dict(zip(posts.post_id, posts.text))
    labels, fails = [], []
    for n, line in enumerate((lab_dir / f"{batch}.jsonl").read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            labels.append(json.loads(line))
        except json.JSONDecodeError:
            fails.append(("(line %d)" % n, "not valid JSON"))
    ids = [l.get("id") for l in labels]
    for pid in texts:
        c = ids.count(pid)
        if c != 1:
            fails.append((pid, f"has {c} labels, needs exactly 1"))
    for pid in set(ids) - set(texts):
        fails.append((pid, "label for a post not in this batch"))
    for lab in labels:
        if lab.get("id") in texts and ids.count(lab["id"]) == 1:
            for p in problems(lab, texts[lab["id"]]):
                fails.append((lab["id"], p))
    if fails:
        log = pd.DataFrame(fails, columns=["post_id", "reason"])
        log.insert(0, "attempt", attempt)
        log.insert(0, "batch", batch)
        log["date"] = date.today().isoformat()
        log.to_csv(FAIL_LOG, mode="a", header=not FAIL_LOG.exists(), index=False)
    bad = sorted({f[0] for f in fails})
    print(f"{batch} attempt {attempt}: {len(texts)} posts, {len(labels)} labels, "
          f"{len(texts) - len([b for b in bad if b in texts])} pass, {len(bad)} fail")
    for pid, reason in fails:
        print("  FAIL", pid, "-", reason)


if __name__ == "__main__":
    main()
