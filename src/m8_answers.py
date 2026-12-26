"""Milestone 8: the nine answers. Claude wrote the answer text from the result files
(m8_profile.csv, m8_reason_table.csv, m8_group_by_reason.csv, m8_unmet_by_reason.csv).
Quotes are pulled from the locked v2 labels by post ID, so they stay word for word.
Writes data/results/m8_nine_answers.csv and m8_survey_questions.csv."""
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results"
lab = {d["id"]: d for d in (json.loads(l) for l in (ROOT / "data/labels/locked/all_labels_v2_locked.jsonl").read_text(encoding="utf-8").splitlines())}
A = [
 ("1. Why do people add shared expenses to an app, and what do they expect to happen next?",
  "Mostly for trips and group outings: they record as they go and expect the app to work out who owes whom, so they can settle once at the end. 48 relevant posts say the app's tracking makes settling easy; trip is the most common group named (48 posts).",
  "48 posts about easy settling; 48 trip posts", "PS-03342", "PS-03900", "partial",
  "What people expect after adding is inferred from praise; few posts describe the moment after adding."),
 ("2. What happens between an expense being added and being settled?",
  "Where a step is named, it is most often recording (68 posts, 66 of them Play Store reviews about the free plan's daily limit), then understanding and trusting the balance (33), then paying (12), marking as settled (10), asking or deciding to pay (10) and agreeing what to share (10). 81 relevant posts name no step.",
  "155 posts with a step named (of 236)", "PS-02108", "PS-00129", "partial",
  "Store reviews mostly describe the app, not the journey of one expense."),
 ("3. Why do some expenses settle in days and others stay open for months?",
  "Public posts almost never say how long settling took: speed is stated in 1 of 236 relevant posts. Only 9 posts show a problem that delays or stops settling: 4 about the person who owes putting it off, 2 about doubted balances, and 1 each about the paid plan, small amounts and the same person always paying. 12 posts show settling without delay.",
  "9 posts block settling; 12 do not; 1 states speed", "PS-02878", "YS-00222", "weak",
  "Too few posts to compare quick and slow expenses. Only the survey and interviews can link reasons to the 7-day target."),
 ("4. How do people settle in practice, and what do they do afterwards?",
  "How money moved is stated in only 10 posts (in app 5, not settled 4, direct UPI 1). 14 posts are about paying outside the app; people pay by another app or bank transfer and then record it by hand, sometimes as a fake cash payment.",
  "10 posts state how; 14 posts about paying outside the app", "PS-02537", "AS-00217", "weak",
  "UPI and cash habits in India are barely visible in English store reviews; the survey must ask directly."),
 ("5. Who tends to pay first, who settles last, and how do they describe their role?",
  "Role is stated in 14 posts: 13 paid first, 1 owes money; 9 of these are YouTube comments. People who pay first describe being taken for granted and friends who say 'next time'. 4 posts are about the same person always paying (all YouTube comments).",
  "14 posts with a role", "YS-00305", "YS-00170", "weak",
  "Almost no one speaks as the person who owes. Interviews must include people who settle last."),
 ("6. What do people check, trust or doubt about the balances they see?",
  "36 posts doubt or do not understand the balance: wrong amounts, simplified debts that cannot be traced back, different balances on different phones, items marked settled without the receiver confirming. 29 posts name what they checked or doubted. After weighting to the app's real rating mix, it is 4.7% of the random Play Store reviews.",
  "36 posts (15 random reviews, 18 reviews about settling, 3 YouTube comments); 29 name the doubt", "PS-02474", "PS-00295", "strong",
  "The kinds of doubt are clear and repeated; how common they are among all users needs the survey."),
 ("7. What do people say to each other, outside the app, about money owed?",
  "Seen mainly in YouTube comments: friction over tiny amounts (10 posts), charging for things offered as a treat or used without asking (10 posts), and people who owe and do not pay back (6 posts). Direct quotes of conversations are rare.",
  "10 + 10 + 6 posts", "YS-00360", "YS-00386", "weak",
  "Private chats (WhatsApp, Reddit, closed forums) are not covered. Interviews must ask how people ask for money."),
 ("8. How does this differ by group type, group size and amount?",
  "Group type is stated in 98 of 236 posts. Trips (48) are mostly store reviews: the paid plan (11) and the app making settling easy (20). Flatmates (16) are mostly YouTube comments about small amounts (5) and what counts as shared (3). Group size was not labelled. Amount shows only through the small-amounts reason.",
  "98 posts with a group type", "YS-00413", "PS-03123", "weak",
  "Group size and amount cannot be compared from these posts; the survey must ask both."),
 ("9. What unmet needs come up again and again?",
  "56 posts name an unmet need. Most common: clearer balances and breakdowns (16 posts), easier entry of expenses and people (12), a one-time price or a looser free limit (11), and paying or recording payments in the app (8). 2 ask to settle single expenses. 3 ask for automatic reminders, which are outside the project limits.",
  "56 posts with an unmet need", "PS-03902", "PS-02554", "partial",
  "Whether these needs would change settling within 7 days must be tested in the survey and interviews."),
]
rows = []
for q, a, n, q1, q2, r, lim in A:
    rows.append({"question": q, "answer": a, "posts_behind": n, "quote_1": lab[q1]["quote"], "quote_1_id": q1,
                 "quote_2": lab[q2]["quote"], "quote_2_id": q2, "strength": r, "only_survey_can_answer": lim})
pd.DataFrame(rows).to_csv(RES / "m8_nine_answers.csv", index=False)
S = ["How many days did your last shared expense take to be fully settled? Which reason fits best?",
     "Who in your group usually pays first, and who settles last? Why?",
     "How did you pay back last time: in the app, direct UPI, cash, or adjusted against another bill?",
     "Have you ever doubted a balance shown in the app? What did you check?",
     "Did you ever avoid asking for money you were owed? What stopped you?",
     "How big was the group and the amount, for an expense that settled quickly and one that stayed open?",
     "Groups that settle easily: what do you do that others do not? (public posts cannot show quiet groups)",
     "Would settling single expenses, or a clearer breakdown, have made you pay sooner?"]
pd.DataFrame({"survey_or_interview_question": S}).to_csv(RES / "m8_survey_questions.csv", index=False)
print(pd.DataFrame(rows)[["question", "strength", "quote_1", "quote_2"]].to_string(index=False))
