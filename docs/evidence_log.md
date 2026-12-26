# AI evidence log

Independent student project. Not affiliated with any app named here.
**Who did what**

- **The researcher** chose the product, approved and changed the themes, labelled 30 test posts by hand, corrected the labelling rules, confirmed the scoring values, and ran the survey and interviews.
- **AI (Claude)** suggested themes and scoring values, labelled the posts under those rules, drafted the text and interview notes, and wrote the code with the researcher's direction.
- **Python** checked every quote and did all the counting.

## 1. Summary

- Question: why shared expenses stay open even when everyone can see the balance and paying is easy. Product studied: Splitwise.
- Public posts show two strong problem areas: the free plan's daily limit stops people recording expenses, and people doubt or cannot follow the balance. Among problems with 10 or more posts in the random group, the paid plan ranks first (score 0.308) and doubted balances second (score 0.282). In 1,000 resamples the paid plan stays on top 605 times and doubted balances 395 times, so the top two are close.
- The 7-day goal starts when an expense is added. "Paid plan blocks recording" and "Adding people or expenses takes effort" happen before that, so they are mostly outside the goal. The strongest problem inside the goal is "Balance confusing or doubted". The final choice comes after the survey and interviews.
- "Paid outside the app" has the highest score (0.408) but only 8 posts in the random group, so it is "too few to rank".
- Public posts almost never say how long settling took: speed is stated in 1 of 236 relevant posts. Which reasons go with the 7-day target must come from the survey and interviews.
- Website: https://why-expenses-stay-open-site.vercel.app

## 2. Sources and number of posts at each step

App choice (Milestone 1): reviews marked by the script as about shared expenses: Splitwise 1,302, Google Pay 11, PhonePe 2. Public 1-2 star share: Splitwise 14.1%, Google Pay 5.6%, PhonePe 9.7%. The researcher chose Splitwise.

Only reviews from 1 January 2024 are used. This left out 585 of 1,302 Splitwise reviews about shared expenses.

| source | collected | after date cut | 5 words or more | cleaned | kept |
|---|---|---|---|---|---|
| Play Store | 12878 | 9028 | 7402 | 7398 | 4923 |
| YouTube (splitting) | 1694 | 1694 | 810 | 803 | 325 |
| YouTube (lending) | 1526 | 1526 | 1030 | 1019 | 439 |
| App Store | 500 | 500 | 456 | 455 | 320 |
| Play Store (other app) | 13 | 13 | 13 | 13 | 13 |
| Total | 16611 | 12761 | 9711 | 9688 | 6020 |

- Word filter check: the AI read 100 posts the first filter removed; 6 of 100 were wrongly removed, so the filter was widened once. On a new 100, 2 of 100.
- YouTube splitting comments: the AI read all 803 cleaned comments without the filter; 204 were relevant. (An earlier random 50: 13 of 50.)
- YouTube lending comments were used only for feelings and behaviour, never to count.
- Google Pay extra evidence (never mixed into Splitwise counts): 2 of 100 filter-matched reviews read were about splitting; 11 of 48 YouTube comments. Direction only.
- Not covered: Reddit, closed forums, private chats. Four web pages were blocked and were not retried.

Sample (Milestone 5): random Play Store group (26 per star), store posts about settling (60 confirmed of 97 read), and YouTube comments.

## 3. How the AI labelled posts, and what Python checked

- The AI read every post and wrote one label with an exact quote of at most 25 words. No keyword rules. The labelling instructions are `prompts/label_v1.md` and `prompts/label_v2.md`.
- `src/check_labels.py` checks every batch: one label per post, the quote is found word for word, every answer is on the allowed list, and the answers fit together.
- label_v1: 267 labels; 3 failed on the first try (2 quotes with accented or curly characters not copied correctly, 1 quote too long); all passed on the second try; 0 rejected.
- label_v2: 357 labels; 18 failed on the first try, all because the AI saved correct labels into the wrong batch file; all passed on the second try; 0 rejected.
- Both label sets are locked as read-only copies with a fingerprint (`data/labels/locked/`).
- Between v1 and v2, 71 of 267 posts changed at least one field (relevant 37, main reason 66, step 18).
- Final v2 sample: random group 130, settling group 60, YouTube 46 relevant posts. The YouTube group is below 60 because the pool ran out. "Other" is 2.5% of relevant posts.

## 4. The AI against itself and against the researcher

Blind copy of the AI on 30 random posts:

| field | agreement |
|---|---|
| relevant | 27 of 30 |
| voice | 23 of 30 |
| group_type | 28 of 30 |
| role | 30 of 30 |
| stuck_step | 21 of 30 |
| main_reason | 23 of 30 |
| second_reason | 29 of 30 |
| speed | 30 of 30 |
| how_settled | 30 of 30 |
| confidence | 22 of 30 |

Speed and how_settled agree only because both said "not stated" every time.

The researcher (when the researcher said "not relevant", only that field is compared):

| field | test 1: 20 posts, label v1 | test 2: 10 new posts, label v2 |
|---|---|---|
| relevant | 16 of 20 | 8 of 10 |
| main_reason | 10 of 16 | 7 of 9 |
| stuck_step | 5 of 16 | 5 of 9 |
| speed | 16 of 16 | 9 of 9 |
| group_type | 13 of 16 | 8 of 9 |
| blocks_settling | not in test 1 | 9 of 9 |

- Test 1 had 16 posts with at least one disagreement; test 2 had 6.
- Where the AI failed most: the step field, and relevance of short YouTube reactions. In test 2, the researcher marked two YouTube comments relevant that the AI marked not relevant, and chose "settled without trouble" or "recorded" where the AI chose "not stated".
- The step field is weak and is used for direction only.

## 5. Where the researcher corrected or rejected AI output

1. Counting: the AI wrote that about 150 older reviews would be left out. A review of the output found the mistake: it was really 585. The researcher approved the correction. Since then every number comes from Python.
2. Relevance: four YouTube comments the AI marked relevant were judged not relevant, because they only react to a video. This became a rule in label_v2.
3. Reason: a comment about paying back through rent was changed from "No agreement on how to split" to "Paid outside the app", marked uncertain.
4. Reason: a post about withdrawal limits for money paid inside the app was changed from "Paid outside the app" to "Other".
5. Codebook: the researcher merged three draft themes into one, dropped one with only 2 comments, and cut the steps to six.

## 6. How the two biases were handled

- Unhappy people post more: the random group has 26 posts per star rating, weighted to the app's public rating mix:

| star | public share % | sample share % |
|---|---|---|
| 1 | 12.7 | 20 |
| 2 | 1.4 | 20 |
| 3 | 2.4 | 20 |
| 4 | 13.7 | 20 |
| 5 | 69.8 | 20 |

- Groups that settle quietly leave no trace: quick-settling reasons are shown separately and not ranked. Only 12 posts say money was settled without delay, and 9 show a problem that delays or stops settling. Questions for the survey and interviews are in `data/results/m8_survey_questions.csv`.

## 7. Ranking

| reason | posts (random group) | weighted share % | close to settling (1-3) | product can change it (1-3) | score |
|---|---|---|---|---|---|
| 1 Paid plan blocks recording | 59 | 15.4 | 1 | 2 | 0.308 |
| 3 Balance confusing or doubted | 15 | 4.7 | 2 | 3 | 0.282 |
| 12 Adding people or expenses takes effort | 10 | 3.1 | 1 | 3 | 0.093 |

The 1-3 values were suggested by the AI and confirmed by the researcher. Note: the 7-day goal starts when an expense is added; the paid plan and adding effort happen before that, so they are mostly outside the goal, and the strongest problem inside it is "Balance confusing or doubted". Groups B and C and blocks_settling are shown beside the score but not multiplied.

Sensitivity (leave one part out):

| version | top reason |
|---|---|
| full score | 1 Paid plan blocks recording |
| without how common | 3 Balance confusing or doubted |
| without closeness | 1 Paid plan blocks recording |
| without changeable | 1 Paid plan blocks recording |

## 8. The nine questions (strength)

| question | strength | posts behind it |
|---|---|---|
| 1. Why do people add shared expenses to an app, and what do they expect to happen next? | partial | 48 posts about easy settling; 48 trip posts |
| 2. What happens between an expense being added and being settled? | partial | 155 posts with a step named (of 236) |
| 3. Why do some expenses settle in days and others stay open for months? | weak | 9 posts block settling; 12 do not; 1 states speed |
| 4. How do people settle in practice, and what do they do afterwards? | weak | 10 posts state how; 14 posts about paying outside the app |
| 5. Who tends to pay first, who settles last, and how do they describe their role? | weak | 14 posts with a role |
| 6. What do people check, trust or doubt about the balances they see? | strong | 36 posts (15 random reviews, 18 reviews about settling, 3 YouTube comments); 29 name the doubt |
| 7. What do people say to each other, outside the app, about money owed? | weak | 10 + 10 + 6 posts |
| 8. How does this differ by group type, group size and amount? | weak | 98 posts with a group type |
| 9. What unmet needs come up again and again? | partial | 56 posts with an unmet need |

## 9. What was tried and did not work

- Speed of settling: almost never stated in public posts, so it was dropped from the score.
- blocks_settling as the delay measure: only 9 posts say yes, too few to multiply into the score.
- Blog and forum posts: four pages were blocked; none used.
- Manual posts from Reddit and other sites: skipped for time.
- Keeping 60 YouTube posts under the stricter relevance rule: the pool ran out at 46.

## 10. Survey (still open)

- Replies: 8. Shared an expense in the last 3 months: 7. Only these are counted.
- Fully paid within 7 days (quick): 4. After more than 7 days, or still not fully paid (slower): 3.
- Used Splitwise in the last 3 months: 5 of 7.

| answer | quick (4) | slower (3) |
|---|---|---|
| Asked someone what an expense was for | 1 | 3 |
| Compared the balance with their own payments or notes | 1 | 2 |
| Paid or asked straight away | 3 | 0 |
| Someone was not sure the amount was right | 2 | 2 |
| Someone was waiting for others to pay first | 1 | 1 |
| Group of 5 to 7 people | 0 | 2 |
| Tracked this expense on Splitwise | 2 | 2 |

- The form was shared in groups the researcher belongs to, so this is not a random sample.
- With so few replies this is an early sign, not proof. It does not show what caused the delay.
- The form did not collect names, email addresses, phone numbers, UPI IDs or bank details.

## 11. Interviews (in progress)

- Done so far: 1 of a planned 5 to 6. More are being arranged.
- People are shown as P1, P2 and so on. Names and payment details are not kept.
- The researcher held each call. A speech tool turned it into text, and AI drafted the notes from that text.

| person | usually settles | expense discussed | group size | tracked on | time to settle |
|---|---|---|---|---|---|
| P1 | quickly | shopping with a friend | 2 | Google Pay split | minutes to a couple of hours |

- P1, why it was quick: he already knew the exact amount and did not need to check it. The request, the payment and the paid mark were in one app.
- P1, when he is owed: he waits, and asks only when he needs the money. Asking directly is uncomfortable for him.
- Limits of P1: the expense was not on Splitwise, and he had no slow case to describe.

## 12. Limits

- Public posts over-represent complaints and app reviews; private talk about money is not visible.
- Store reviews are English only; Hindi and Hinglish appear only in YouTube comments.
- Group size and amount were not labelled and cannot be compared.
- The labels are by one AI, checked on 30 + 30 posts; the step field is weak.
- Public posts do not measure settling within 7 days. The survey and interviews ask about it, but with small numbers.
