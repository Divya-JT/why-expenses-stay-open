"""Milestone 10: write docs/evidence_log.md (first draft).

Every number is read from a file in data/results/ when this script runs, so the
log can be rebuilt if a number changes. The text around the numbers was written
by Claude. Corrections listed are only those recorded in docs/decisions.md.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
R = ROOT / "data/results"


def part(name):
    f = ROOT / "docs" / name
    return f.read_text(encoding="utf-8").strip() if f.exists() else "To be added."


def rd(name, **k):
    return pd.read_csv(R / name, encoding="utf-8-sig", **k)


def n(x):
    x = float(x)
    return f"{int(x):,}" if x == int(x) else f"{x:g}"


def md(df):
    names = {"A_posts": "posts (random group)", "A_share_weighted_%": "weighted share %", "closeness": "close to settling (1-3)",
             "changeable": "product can change it (1-3)", "posts_behind": "posts behind it"}
    cols = [names.get(c, str(c).replace("_", " ")) for c in df.columns]
    lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join("" if pd.isna(v) else (n(v) if isinstance(v, float) else str(v)) for v in r) + " |")
    return "\n".join(lines)


m1 = rd("m1_comparison.csv").set_index("app")
pub = rd("m2_public_rating_totals.csv").set_index("app")
year = rd("m3_splitwise_by_year.csv").set_index("year")
src = rd("m3_counts_v2.csv")
f1 = rd("m3_filter_check_v1_claude.csv")
f2 = rd("m3_filter_check_v2_claude.csv")
yt50 = rd("m3_youtube_sample50_claude.csv")
ytrel = rd("m4_youtube_relevance.csv")
theme = rd("m4_theme_reading.csv")
bchk = rd("m5_groupB_check.csv")
v1 = rd("m6_counts.csv").set_index("measure")["count"]
v2 = rd("m6_v2_counts.csv").set_index("measure")["count"]
fail1 = rd("m6_check_failures.csv")
fail2 = rd("m6_check_failures_v2.csv")
chg = rd("m6_v1_v2_changes.csv").set_index("field")
selfag = rd("m7_self_agreement.csv")
hum = rd("m7_human_agreement_table.csv")
h1dis = rd("m7_human1_disagreements.csv")
h2dis = rd("m7_human2_disagreements.csv")
reasons = rd("m8_reason_table.csv")
sens = rd("m8_sensitivity.csv")
boot = rd("m8_bootstrap.csv")
mix = rd("m8_rating_mix.csv")
nine = rd("m8_nine_answers.csv")
gp_rev = rd("gpay_reviews_sample100_claude.csv")
gp_yt = rd("gpay_youtube_claude_reading.csv")

dropped = int(year.loc[:, "shared_expense"].sum() - year.loc[2024:, "shared_expense"].sum())
total_shared = int(year["shared_expense"].sum())
ranked = reasons[reasons.status == "ranked"].sort_values("rank")
few2 = reasons[reasons.reason.str.startswith("2 ")].iloc[0]
btop = boot.set_index("top reason")["times_top_of_1000"]
b_read = int((bchk.confirmed != "not read").sum())
b_yes = int((bchk.confirmed == "yes").sum())
store_theme = theme[theme.group.str.contains("store", case=False, na=False)] if "group" in theme else theme

txt = f"""# AI evidence log

Independent student project. Not affiliated with any app named here.
**Who did what**

- **The researcher** chose the product, approved and changed the themes, labelled 30 test posts by hand, corrected the labelling rules, confirmed the scoring values, and ran the survey and interviews.
- **AI (Claude)** suggested themes and scoring values, labelled the posts under those rules, drafted the text and interview notes, and wrote the code with the researcher's direction.
- **Python** checked every quote and did all the counting.

## 1. Summary

- Question: why shared expenses stay open even when everyone can see the balance and paying is easy. Product studied: Splitwise.
- Public posts show two strong problem areas: the free plan's daily limit stops people recording expenses, and people doubt or cannot follow the balance. Among problems with 10 or more posts in the random group, the paid plan ranks first (score {ranked.iloc[0].score:g}) and doubted balances second (score {ranked.iloc[1].score:g}). In 1,000 resamples the paid plan stays on top {n(btop.get(ranked.iloc[0].reason, 0))} times and doubted balances {n(btop.get(ranked.iloc[1].reason, 0))} times, so the top two are close.
- The 7-day goal starts when an expense is added. "Paid plan blocks recording" and "Adding people or expenses takes effort" happen before that, so they are mostly outside the goal. The strongest problem inside the goal is "Balance confusing or doubted". The final choice comes after the survey and interviews.
- "Paid outside the app" has the highest score ({few2.score:g}) but only {n(few2.A_posts)} posts in the random group, so it is "too few to rank".
- Public posts almost never say how long settling took: speed is stated in {n(v2['speed stated (relevant)'])} of {n(v2['relevant yes'])} relevant posts. Which reasons go with the 7-day target must come from the survey and interviews.
- Website: https://why-expenses-stay-open-site.vercel.app

## 2. Sources and number of posts at each step

App choice (Milestone 1): reviews marked by the script as about shared expenses: Splitwise {n(m1.loc['Splitwise','script_shared'])}, Google Pay {n(m1.loc['Google Pay','script_shared'])}, PhonePe {n(m1.loc['PhonePe','script_shared'])}. Public 1-2 star share: Splitwise {n(pub.loc['Splitwise','low_star_%'])}%, Google Pay {n(pub.loc['Google Pay','low_star_%'])}%, PhonePe {n(pub.loc['PhonePe','low_star_%'])}%. The researcher chose Splitwise.

Only reviews from 1 January 2024 are used. This left out {n(dropped)} of {n(total_shared)} Splitwise reviews about shared expenses.

{md(src)}

- Word filter check: the AI read 100 posts the first filter removed; {n((f1.wrongly_removed=='yes').sum())} of {n(len(f1))} were wrongly removed, so the filter was widened once. On a new 100, {n((f2.wrongly_removed=='yes').sum())} of {n(len(f2))}.
- YouTube splitting comments: the AI read all {n(len(ytrel))} cleaned comments without the filter; {n((ytrel.relevant=='yes').sum())} were relevant. (An earlier random 50: {n((yt50.really_shared=='yes').sum())} of 50.)
- YouTube lending comments were used only for feelings and behaviour, never to count.
- Google Pay extra evidence (never mixed into Splitwise counts): {n((gp_rev.really_shared=='yes').sum())} of {n(len(gp_rev))} filter-matched reviews read were about splitting; {n((gp_yt.really_shared=='yes').sum())} of {n(len(gp_yt))} YouTube comments. Direction only.
- Not covered: Reddit, closed forums, private chats. Four web pages were blocked and were not retried.

Sample (Milestone 5): random Play Store group (26 per star), store posts about settling ({n(b_yes)} confirmed of {n(b_read)} read), and YouTube comments.

## 3. How the AI labelled posts, and what Python checked

- The AI read every post and wrote one label with an exact quote of at most 25 words. No keyword rules. The labelling instructions are `prompts/label_v1.md` and `prompts/label_v2.md`.
- `src/check_labels.py` checks every batch: one label per post, the quote is found word for word, every answer is on the allowed list, and the answers fit together.
- label_v1: {n(v1['labels saved'])} labels; {n(len(fail1))} failed on the first try ({n((fail1.reason.str.contains('quote not found')).sum())} quotes with accented or curly characters not copied correctly, {n((fail1.reason.str.contains('longer')).sum())} quote too long); all passed on the second try; {n(v1['labels rejected'])} rejected.
- label_v2: {n(v2['v2 labels saved'])} labels; {n(len(fail2))} failed on the first try, all because the AI saved correct labels into the wrong batch file; all passed on the second try; {n(v2['labels rejected'])} rejected.
- Both label sets are locked as read-only copies with a fingerprint (`data/labels/locked/`).
- Between v1 and v2, {n(chg.loc['any field','changed'])} of {n(chg.loc['any field','of'])} posts changed at least one field (relevant {n(chg.loc['relevant','changed'])}, main reason {n(chg.loc['main_reason','changed'])}, step {n(chg.loc['stuck_step','changed'])}).
- Final v2 sample: random group {n(v2['group A relevant'])}, settling group {n(v2['group B relevant'])}, YouTube {n(v2['group C relevant'])} relevant posts. The YouTube group is below 60 because the pool ran out. "Other" is {n(v2['main_reason Other, % of relevant'])}% of relevant posts.

## 4. The AI against itself and against the researcher

Blind copy of the AI on 30 random posts:

{md(selfag[['field','agreement']])}

Speed and how_settled agree only because both said "not stated" every time.

The researcher (when the researcher said "not relevant", only that field is compared):

{md(hum)}

- Test 1 had {n(h1dis.post_id.nunique())} posts with at least one disagreement; test 2 had {n(h2dis.post_id.nunique())}.
- Where the AI failed most: the step field, and relevance of short YouTube reactions. In test 2, the researcher marked two YouTube comments relevant that the AI marked not relevant, and chose "settled without trouble" or "recorded" where the AI chose "not stated".
- The step field is weak and is used for direction only.

## 5. Where the researcher corrected or rejected AI output

1. Counting: the AI wrote that about 150 older reviews would be left out. A review of the output found the mistake: it was really {n(dropped)}. The researcher approved the correction. Since then every number comes from Python.
2. Relevance: four YouTube comments the AI marked relevant were judged not relevant, because they only react to a video. This became a rule in label_v2.
3. Reason: a comment about paying back through rent was changed from "No agreement on how to split" to "Paid outside the app", marked uncertain.
4. Reason: a post about withdrawal limits for money paid inside the app was changed from "Paid outside the app" to "Other".
5. Codebook: the researcher merged three draft themes into one, dropped one with only 2 comments, and cut the steps to six.

## 6. How the two biases were handled

- Unhappy people post more: the random group has 26 posts per star rating, weighted to the app's public rating mix:

{md(mix)}

- Groups that settle quietly leave no trace: quick-settling reasons are shown separately and not ranked. Only {n(v2['blocks_settling no'])} posts say money was settled without delay, and {n(v2['blocks_settling yes'])} show a problem that delays or stops settling. Questions for the survey and interviews are in `data/results/m8_survey_questions.csv`.

## 7. Ranking

{md(ranked[['reason','A_posts','A_share_weighted_%','closeness','changeable','score']])}

The 1-3 values were suggested by the AI and confirmed by the researcher. Note: the 7-day goal starts when an expense is added; the paid plan and adding effort happen before that, so they are mostly outside the goal, and the strongest problem inside it is "Balance confusing or doubted". Groups B and C and blocks_settling are shown beside the score but not multiplied.

Sensitivity (leave one part out):

{md(sens[['version','top reason']])}

## 8. The nine questions (strength)

{md(nine[['question','strength','posts_behind']])}

## 9. What was tried and did not work

- Speed of settling: almost never stated in public posts, so it was dropped from the score.
- blocks_settling as the delay measure: only {n(v2['blocks_settling yes'])} posts say yes, too few to multiply into the score.
- Blog and forum posts: four pages were blocked; none used.
- Manual posts from Reddit and other sites: skipped for time.
- Keeping 60 YouTube posts under the stricter relevance rule: the pool ran out at {n(v2['group C relevant'])}.

## 10. Survey (still open)

{part("survey_section.md")}

## 11. Interviews (in progress)

{part("interviews_section.md")}

## 12. Limits

- Public posts over-represent complaints and app reviews; private talk about money is not visible.
- Store reviews are English only; Hindi and Hinglish appear only in YouTube comments.
- Group size and amount were not labelled and cannot be compared.
- The labels are by one AI, checked on 30 + 30 posts; the step field is weak.
- Public posts do not measure settling within 7 days. The survey and interviews ask about it, but with small numbers.
"""
(ROOT / "docs/evidence_log.md").write_text(txt, encoding="utf-8")
print("written", len(txt.splitlines()), "lines")
