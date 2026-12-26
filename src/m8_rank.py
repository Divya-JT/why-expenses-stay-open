"""Milestone 8: weighting, ranking, sensitivity and resampling (label_v2, locked).

score = how common (group A, weighted to Splitwise's public rating mix)
        x closeness to settling (1-3) x how much the product can change it (1-3)
The 1-3 values were suggested by Claude and confirmed by the researcher (26 Dec 2026).
Only problem reasons are ranked; quick-settling reasons are shown separately.
Group B and C counts and blocks_settling are shown beside the score, never multiplied.
Reasons with fewer than 10 group-A posts are "too few to rank".
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results"
lab = pd.DataFrame([json.loads(l) for l in (ROOT / "data/labels/locked/all_labels_v2_locked.jsonl")
                    .read_text(encoding="utf-8").splitlines()])
rel = lab[lab.relevant == "yes"].copy()
rel["grp"] = rel.sample_group.str[0]
A = rel[rel.grp == "A"].copy()
A["star"] = A.star.str[0]

pub = pd.read_csv(RES / "m2_public_rating_totals.csv").set_index("app").loc["Splitwise"]
mix = pd.Series({s: pub[f"star{s}"] for s in "12345"}, dtype=float)
mix = mix / mix.sum()

# Values suggested by Claude, confirmed by the researcher (26 Dec 2026), with written reasons.
VALUES = {
 "1 Paid plan blocks recording": (1, 2,
   "Far from settling: it stops recording, and people can still settle outside the app.",
   "The product owner controls the free limit and pricing, but changing the business model is costly."),
 "2 Paid outside the app": (3, 2,
   "Happens at the pay and mark-as-settled steps, right at settling.",
   "Recording an outside payment can be made easier; changing payments or UPI is out of scope."),
 "3 Balance confusing or doubted": (2, 3,
   "Happens at the balance step, just before someone decides to pay.",
   "Clearer balances, breakdowns and edit history are pure product design."),
 "4 Only the whole balance can be settled": (3, 3,
   "It is the settling action itself.",
   "Settling single expenses is a ledger feature, with no payment change."),
 "5 Awkward to ask": (3, 1,
   "Happens at the ask-to-pay step.",
   "Mainly social; the obvious lever (reminders or nudges) is outside the project limits."),
 "6 Ower keeps postponing": (3, 1,
   "Happens at the ask-to-pay step.",
   "Mainly behaviour of the ower; reminders and rewards are outside the project limits."),
 "7 Small amounts: count or let go": (2, 2,
   "Shapes whether people ask at all for small sums.",
   "Settings for rounding or letting small amounts go are possible, but the clash is social."),
 "10 Same person always pays": (2, 2,
   "Shapes who fronts money and who must collect.",
   "The app could show the pattern of who pays first, but the habit is social."),
 "11 No agreement on what is shared or how to split": (1, 2,
   "Earliest step: before anything is recorded.",
   "Split rules can be agreed in the app, but much of it is talk outside the app."),
 "12 Adding people or expenses takes effort": (1, 3,
   "At the recording step, early in the journey.",
   "Entering expenses and adding people is pure product design."),
}
QUICK = ["8 Pay your own share now", "9 Taking turns, evening out", "13 App does the math, so it settles"]


def weighted_share(df, reason):
    by = df.groupby("star")
    return sum(mix[s] * (g.main_reason == reason).mean() for s, g in by)


reasons = sorted(set(rel.main_reason) - {"not stated"}, key=lambda r: int(r.split()[0]))
rows = []
for r in reasons:
    sub = rel[rel.main_reason == r]
    rows.append({
        "reason": r,
        "type": "quick-settling" if r in QUICK else ("other" if r.startswith("14") else "problem"),
        "A_posts": int((A.main_reason == r).sum()),
        "A_share_unweighted_%": round(100 * (A.main_reason == r).mean(), 1),
        "A_share_weighted_%": round(100 * weighted_share(A, r), 1),
        "B_posts": int((sub.grp == "B").sum()),
        "C_posts": int((sub.grp == "C").sum()),
        "blocks_yes": int((sub.blocks_settling == "yes").sum()),
        "blocks_no": int((sub.blocks_settling == "no").sum()),
        "blocks_not_stated": int((sub.blocks_settling == "not stated").sum()),
    })
t = pd.DataFrame(rows)
t["closeness"] = t.reason.map(lambda r: VALUES.get(r, (None,))[0])
t["changeable"] = t.reason.map(lambda r: VALUES.get(r, (None, None))[1])
t["closeness_reason"] = t.reason.map(lambda r: VALUES.get(r, ("", "", "", ""))[2])
t["changeable_reason"] = t.reason.map(lambda r: VALUES.get(r, ("", "", "", ""))[3])
t["values_status"] = np.where(t.type == "problem", "confirmed by the researcher, 26 Dec 2026", "")
prob = t.type == "problem"
t["score"] = np.where(prob, t["A_share_weighted_%"] / 100 * t.closeness * t.changeable, np.nan)
t["score"] = t.score.round(4)
rankable = prob & (t.A_posts >= 10)
t["status"] = np.where(~prob, "not ranked (" + t.type + ")",
                       np.where(rankable, "ranked", "too few to rank"))
t.loc[rankable, "rank"] = t.loc[rankable, "score"].rank(ascending=False, method="min").astype(int)
t.to_csv(RES / "m8_reason_table.csv", index=False)

# Weighting before/after for every main_reason incl. not stated (bias 1).
w = pd.DataFrame([(r, int((A.main_reason == r).sum()), round(100 * (A.main_reason == r).mean(), 1),
                   round(100 * weighted_share(A, r), 1)) for r in sorted(A.main_reason.unique())],
                 columns=["main_reason", "A_posts", "share_before_%", "share_after_weighting_%"])
w.to_csv(RES / "m8_weighting_before_after.csv", index=False)
pd.DataFrame({"star": list(mix.index), "public_share_%": (100 * mix).round(1).values,
              "sample_share_%": (100 * A.star.value_counts(normalize=True).reindex(list("12345"))).round(1).values}
             ).to_csv(RES / "m8_rating_mix.csv", index=False)

# Sensitivity: drop one part at a time (rankable reasons only).
R = t[rankable].set_index("reason")
parts = {"full score": R["A_share_weighted_%"] * R.closeness * R.changeable,
         "without how common": R.closeness * R.changeable,
         "without closeness": R["A_share_weighted_%"] * R.changeable,
         "without changeable": R["A_share_weighted_%"] * R.closeness}
sens = []
for k, s in parts.items():
    order = s.sort_values(ascending=False)
    ties = (order == order.iloc[0]).sum()
    sens.append((k, order.index[0] + (" (tied)" if ties > 1 else ""), " > ".join(order.index)))
pd.DataFrame(sens, columns=["version", "top reason", "order"]).to_csv(RES / "m8_sensitivity.csv", index=False)

# 1,000 resamples of group A within each star (seed 42), same rankable set.
rng = np.random.default_rng(42)
tops = []
for _ in range(1000):
    bs = pd.concat([g.iloc[rng.integers(0, len(g), len(g))] for _, g in A.groupby("star")])
    sc = {r: weighted_share(bs, r) * R.loc[r, "closeness"] * R.loc[r, "changeable"] for r in R.index}
    best = max(sc.values())
    winners = [r for r, v in sc.items() if v == best]
    tops.append(winners[0] if len(winners) == 1 else "tie")
boot = pd.Series(tops).value_counts().rename_axis("top reason").reset_index(name="times_top_of_1000")
boot.to_csv(RES / "m8_bootstrap.csv", index=False)

print(t[["reason", "type", "A_posts", "A_share_unweighted_%", "A_share_weighted_%", "B_posts", "C_posts",
         "blocks_yes", "closeness", "changeable", "score", "status", "rank"]].to_string(index=False))
print(pd.read_csv(RES / "m8_sensitivity.csv").to_string(index=False))
print(boot.to_string(index=False))
print(w.to_string(index=False))
