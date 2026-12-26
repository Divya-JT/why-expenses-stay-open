"""Count the survey answers and write docs/survey_section.md.

Put the newest download from Google Forms at data/survey/responses.csv, then run
this file. Only counts are written. No single reply is shown.
Quick = fully paid within 7 days. Slower = after 7 days, or still not fully paid.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "data/survey/responses.csv", encoding="utf-8-sig", dtype=str).fillna("")


def col(num):
    return next(c for c in d.columns if c.strip().startswith(f"{num}. "))


ok = d[d[col(1)].str.startswith("Yes")]
paid = ok[col(7)]
QUICK = {"Same day", "Within 7 days"}
SLOW = {"After more than 7 days", "It is still not fully paid"}
unknown = set(paid) - QUICK - SLOW
q, s = ok[paid.isin(QUICK)], ok[paid.isin(SLOW)]


def has(df, num, text):
    return int(df[col(num)].str.contains(text, regex=False).sum())


rows = [
    ("Asked someone what an expense was for", 10, "Asked someone what an expense was for"),
    ("Compared the balance with their own payments or notes", 10, "Compared it with my own payments or notes"),
    ("Paid or asked straight away", 10, "Paid or asked straight away"),
    ("Someone was not sure the amount was right", 8, "Someone was not sure the amount was right"),
    ("Someone was waiting for others to pay first", 8, "Someone was waiting for others to pay first"),
    ("Group of 5 to 7 people", 3, "5 to 7"),
    ("Tracked this expense on Splitwise", 6, "Splitwise"),
]
out = [f"- Replies: {len(d)}. Shared an expense in the last 3 months: {len(ok)}. Only these are counted.",
       f"- Fully paid within 7 days (quick): {len(q)}. After more than 7 days, or still not fully paid (slower): {len(s)}.",
       f"- Used Splitwise in the last 3 months: {has(ok, 12, 'Splitwise')} of {len(ok)}.", ""]
if unknown:
    out.insert(2, f"- Paid time not clear: {int(paid.isin(unknown).sum())}. Left out of the table.")
out += [f"| answer | quick ({len(q)}) | slower ({len(s)}) |", "|---|---|---|"]
out += [f"| {name} | {has(q, n, t)} | {has(s, n, t)} |" for name, n, t in rows]
out += ["", "- The form was shared in groups the researcher belongs to, so this is not a random sample.",
        "- With so few replies this is an early sign, not proof. It does not show what caused the delay.",
        "- The form did not collect names, email addresses, phone numbers, UPI IDs or bank details."]
(ROOT / "docs/survey_section.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
