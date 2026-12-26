# Decisions

Every decision and correction, with date and reason.

## 24 Dec 2026: App chosen: Splitwise (decided by the researcher, Milestone 2)

**The researcher's reason:** Splitwise has 1,302 reviews about shared expenses and 391 about settling, against 11 and 4 for Google Pay and 2 and 1 for PhonePe. It also has the highest share of 1 and 2 star ratings.

**Checked against files:**
- Script counts: data/results/m1_comparison.csv.
- Public 1 and 2 star share, from Play Store India rating totals (data/results/m2_public_rating_totals.csv, collected 24 Dec 2026): Splitwise 14.1% of 195,086 ratings, Google Pay 5.6% of 13,529,599, PhonePe 9.7% of 14,456,097. Claude checked this before recording it: the claim is correct.
- Claude's reading of the seed-42 sample: Splitwise 58 of 60 really about shared expenses and 20 of 60 about settling; Google Pay 9 of 11 and 5 of 11; PhonePe 2 of 2 and 1 of 2.

**Weak points found in Milestone 1:**
- Time periods differ. Google Pay and PhonePe reviews cover only Apr/May to Dec 2026. Splitwise reviews go back to 2011. The counts are not like for like.
- Splitwise 2-star (1,520) and 3-star (1,558) are below the 2,000 cap; the store returned no more.
- The script collects English reviews only (lang="en"), so Hindi and Hinglish reviews are likely missing.
- 4 reviews have empty text.
- Google Pay (11) and PhonePe (2) counts are too small to rely on.
- Because the script takes the newest 2,000 reviews per star, older Splitwise years contain no 1-star or 5-star reviews (see data/results/m3_splitwise_by_year.csv).

**Other apps:** the 11 Google Pay and 2 PhonePe shared-expense reviews are kept as extra evidence, clearly marked, in data/raw/extra_evidence_other_apps.csv.

## 24 Dec 2026: Correction approved by the researcher: older reviews lost is 585, not "about 150" (Milestone 3)

**What Claude wrote:** "we lose about 150 older 2-, 3- and 4-star reviews" if we start at 2024.
**What a review of the output found:** 1,302 minus 717 is 585. Claude checked data/results/m3_splitwise_by_year.csv: Splitwise shared-expense reviews before 2024 total 585. Claude's number was wrong. The researcher approved the correction.
**Where it was saved:** only in Claude's chat message. No file contained it, so no file needed fixing.
**Lesson:** Claude had worked the number out in its head, which breaks the rule that Python does all counting. Every number shown to the researcher must come from a Python output.

## 24 Dec 2026: Start date 1 January 2024 for Splitwise store reviews (decided by the researcher)

**Reason:** only from 2024 onward are all five star ratings present, and recent reviews describe the app as it is now. Older reviews stay in data/raw and are only left out of the clean data.

## 24 Dec 2026: More Splitwise 1-star and 5-star reviews collected (asked for by the researcher)

**Why:** with the 2,000 limit, the oldest 1-star review was 2024-09-05 and the oldest 5-star review was 2024-07-24, so 2024 was not fully covered.
**What:** src/m3_topup_splitwise.py, same settings and word rules as the original script, collected until each rating reached past 1 January 2024. 3,800 new reviews saved in data/raw/splitwise_topup.csv. Now 1-star: 5,000 (oldest 2023-12-30); 5-star: 2,800 (oldest 2023-12-28). Counts: data/results/m3_splitwise_play_by_star.csv.

## 24 Dec 2026: Wide filter changed from v1 to v2 (Milestone 3, by the plan's rule)

**Why:** Claude read 100 random posts removed by filter v1 (seed 42) and found 6 wrongly removed (more than the limit of 5). Examples: a Hinglish post saying a friend has not paid the money yet ("pese" was not in the word list), a Spanish post about splitting expenses, a post about car pooling. File: data/results/m3_filter_check_v1_claude.csv.
**Change:** added transaction, payment, calculation, maths, car pool, dost, yaar, pese, rupee, Rs, ₹, and Spanish/French split words.
**Result:** a new sample of 100 removed posts had 2 wrongly removed. File: data/results/m3_filter_check_v2_claude.csv. Not repeated again, as the plan allows one repeat.

## 24 Dec 2026: YouTube Data API allowed for public comments (decided by the researcher)

**Decision:** the official YouTube Data API may be used to collect public YouTube comments. It is not an AI API. Claude still does all the reading and labelling.
**Safeguards:** the key is stored as YOUTUBE_API_KEY in .env. Claude found .env was not in .gitignore and added it. Claude never opens, prints or shows the key; only src/youtube_api.py reads it. Collection stays within the free daily limit. Commenter usernames and channel names are never saved; personal details are hidden.
**Key test:** one request (1 unit) on 24 Dec 2026 worked.
**Rule change:** CLAUDE.md rule 1 updated. MASTER_PROMPT.md is left as the researcher wrote it; this entry and CLAUDE.md record the exception.

## 24 Dec 2026: Public web pages found by web search may be added (decided by the researcher)

**Decision:** Claude may use web search to find public blogs, articles and forum posts from India about sharing expenses. Only text Claude really opened and read is saved, with its link. Reddit is never opened, and no block is worked around.

## 24 Dec 2026: YouTube video list: The researcher's changes, lending rule, extra searches

**Removed by the researcher** (data/raw/youtube_videos_removed_by_hand.csv):
- "Renting in Bangalore: THE TRUTH": mostly about rent and brokers, not sharing expenses.
- "How to use Splitwise with YNAB": not Indian.
- "What's the best way to pay rent with roommates?": may not be Indian; rent only.

**Lending rule (the researcher):** every comment from a lending video is marked "lending" (source "YouTube (lending)", role "lending - feelings and behaviour only, never counted for how common"). These are used only to understand feelings and behaviour and are never included when counting how common a reason is.

**Second look (the researcher asked):** the 5 Telugu/Kannada videos: none were about splitting shared expenses (3 lending, 1 interview, 1 Google Pay tricks). Of the 164 videos with fewer than 10 comments, 34 with at least 1 comment were really about splitting and were added. Videos with 0 comments were not added (nothing to collect).

**Round 2 searches (the researcher asked; no approval needed):** 12 searches (English, Hindi, Hinglish, Tamil) on who pays on friends' trips, hostel/PG kharcha, couples 50-50, office lunch bills, friends fighting over trip money. 229 new videos; Claude kept 16 that clearly fit. Two searches returned nothing ("PG roommates expenses split hindi", "roommate selavu share tamil").

**Final list:** 78 videos (67 splitting, 11 lending): data/raw/youtube_videos_final.csv. Comments from 2024-01-01: 1,694 splitting, 1,526 lending. Quota used on 24 Dec 2026: about 3,150 of 10,000 units.

## 24 Dec 2026: Web search: no posts saved

Claude searched for public Indian blogs, articles and forum posts. Pages with real people's own words (Technofino forum thread on Splitwise Pro, a MouthShut Splitwise review, a Medium post, a Glassdoor India community post on lending) all refused automated reading (HTTP 403). They were not retried and no block was worked around. Other results were marketing blogs by bill-splitting app companies, which are not user voices, so they were not saved. Result: 0 web posts. The researcher can paste any of these pages into data/raw/manual_posts.txt herself if she wants them.

## 24 Dec 2026: Reading 50 random YouTube splitting comments

Claude read 50 random cleaned YouTube splitting comments (seed 42; data/results/m3_youtube_sample50_claude.csv). 13 of 50 were really about shared expenses. The wide filter kept 10 of these 13 and removed 3. Filter v2 was not changed, because the plan allows only one repeat of the filter check; this is reported as a weak point.

## 24 Dec 2026: Manual posts skipped; Reddit and closed forums not covered (decided by the researcher)

**Reason:** the researcher's Claude plan ends on 27 December 2026, so Milestones 4 to 10 must be finished before then. There is no time to collect posts by hand.
**Effect (a limit of this project):** Reddit and closed or login-only forums are not covered. Web forum pages found by search refused automated reading (see the web search entry). Everyday talk that does not name an app comes only from YouTube comments.

## 24 Dec 2026: Milestone 5 sample about 250 relevant posts, not 400 (decided by the researcher)

**Reason:** the same deadline (plan ends 27 December 2026). Claude must read and label every sampled post, and 250 is the minimum the plan allows. Fewer posts means wider uncertainty in Milestone 8, which will be reported.

## 24 Dec 2026: Milestone 4 reading rules (decided by the researcher)

- YouTube splitting comments: no word filter. Claude reads all 803 cleaned comments and marks each relevant or not.
- 120 posts read for themes: about 50 from YouTube, the rest across every star rating in both stores.
- At most 20 of the 120 may be mainly about the paid plan, ads or the daily limit; these form one theme. Skipped posts are counted.
- Lending comments and Google Pay posts are never used to create a theme.

## 24-25 Dec 2026: Extra evidence - Google Pay (asked for by the researcher; never mixed into Splitwise counts)

- Play Store reviews: 46,060 new Google Pay reviews from 2024 onward (data/raw/gpay_reviews_extra.csv), no refusals. 1-star reaches back only to Dec 2025, 4-star to Feb 2026, 5-star to Dec 2026, because of the 10,000-per-star cap; 2-star and 3-star reach 2024.
- Filter: the full wide filter v2 matched 7,994 of 14,292 cleaned reviews, because payment words (money, UPI, transaction) are in almost every payment-app review. Claude used only the splitting part of the filter: 1,273 matches. Flaw found while reading: "owing" also matches "showing", and "share" matches "share screenshot".
- Claude read 100 random matches (seed 42): 2 of 100 were about splitting (data/results/gpay_reviews_sample100_claude.csv).
- YouTube: 5 searches, 28 videos kept, 48 comments from 2024, 11 relevant (data/results/gpay_youtube_claude_reading.csv).

## 25 Dec 2026: Google Pay evidence closed; its limits (the researcher)

No more Google Pay data is collected or read. Limits: splitting is rare in Google Pay reviews (2 of 100 filter matches read); 1-, 4- and 5-star reviews reach back only to late 2025 or 2026 because of the 10,000-per-star cap; the filter that found matches had word-boundary flaws ("owing" in "showing", "share" in "share screenshot"); YouTube gave only 48 comments from 2024 (11 relevant). Use as direction only, never in counts.

## 25 Dec 2026: Codebook decisions by the researcher (Milestone 4)

- Merged 11 (fair split), 12 (treat or split) and 13 (shared things never recorded) into "No agreement on what is shared or how to split". Reason: all three are about the group never agreeing what counts as shared and how.
- Dropped 16 (cannot afford). Reason: only 2 comments, and it is about joining a trip, not settling.
- Theme 10 renamed "Same person always pays"; the receipt quote moved to the effort theme. Reason: the receipt quote is about the work of entering, not about who pays.
- Renamed 2 to "Paid outside the app" and 14 to "Adding people or expenses takes effort".
- Added "Other". Claude must tell the researcher if more than 10% of labelled posts become "Other".
- Added one line per pair of similar themes on how to choose.
- Steps reduced to 6: agreed what to share, recorded, balance understood and trusted, someone asks or decides to pay, paid, marked as settled; plus "settled without trouble" and "not stated". Reason: simpler to label consistently.

## 25 Dec 2026: Milestone 5 sampling (the researcher)

250 relevant posts in 3 separate groups:
- Play Store random: 130 (26 per star). Only this group, weighted to the real rating mix, is used for how common a reason is.
- Store posts about settling, owing or paying back: 60, both stores, whole-word matching only, each read by Claude to confirm it fits.
- YouTube splitting comments: 60 random from the relevant ones.
Posts already read for themes are left out.

## 25 Dec 2026: Milestone 6 result: "Other" above 10%

27 of 246 relevant posts (11.0%) got main reason "14 Other" under label_v1, just above the 10% line. Most were short 4-5 star praise with no reason. Claude reported it to the researcher.

## 25 Dec 2026: The researcher's decisions on the 16 disagreements (Milestone 7, check 2)

The researcher's first labels (data/golden/golden_labels_human.csv) are not changed. Agreement before her decisions: relevant 16/20, main_reason 10/20, stuck_step 8/20, speed 20/20 (all "not stated"), group_type 16/20.

Real cases where the researcher overruled Claude:
- G03, G09, G10, G19 (YouTube comments): not relevant. Reason: they only react to a video or give an opinion; no real experience of sharing money. For G10 ("5 kuch bhi 2000 month ka"), the researcher noted "5" may be a typing mistake for "bhai"; Claude's translation took "5" as 5 rupees. See the note below.
- G14 ("Not venmoing each other … She pays 500 instead of 200 of rent now"): main reason 2, Paid outside the app. Reason: she seems to pay back through the rent instead of sending money. Could also be 11, so marked uncertain.
- G16 (Splitwise Pay withdrawal limits): main reason 14, Other. Reason: the money was paid inside the app; the problem is withdrawing it.

The researcher accepted Claude's answer:
- G05, G07, G15, G18: step "not stated". The app is easy, but the post does not say the money was settled.
- G08: main reason 1. The complaint is about the paid plan.
- G01, G11, G12, G13, and group type for G05: the guide supports Claude's answers.

Left open: G02 (main reason: The researcher 3, Claude 7).

Note on G10: the comment sits under a video about counting 5-rupee amounts, where another comment says "5-5₹ krke hi 2000 ho jate h month ka" (YS-00388). So "5" as 5 rupees is possible; "bhai" is also possible. The translation is uncertain either way. Under the new relevance rule the post is not relevant in both readings.

## 25 Dec 2026: New labelling rules, label_v2 (the researcher)

- Relevant needs a real experience, habit or problem of sharing expenses, or of using the app for it. Jokes, opinions and reactions to a video are not relevant.
- "Settled without trouble" only if the post says the money was settled easily.
- "Paid outside the app" includes paying back through rent or another bill.
- Step means what the person was trying to do when the problem happened. Wrong amount = balance. Cannot add an expense = recorded.
- Short praise with no reason gets main reason "not stated", not "Other".
- New field blocks_settling: yes, no, not stated. Yes only if the post shows the problem delays or stops people from settling.
- From G16 (Claude applied it to similar posts): money already paid inside the app but held or slow to withdraw is "14 Other", not "2 Paid outside the app".
- All posts are labelled again with label_v2. The v1 labels stay locked. YouTube posts that become not relevant are replaced from unused relevant YouTube comments, so group C stays near 60.

## 25 Dec 2026: Speed is not used in the Milestone 8 score (the researcher)

Almost no post states how fast an expense was settled (speed was "not stated" in all 30 posts of the self-check and all 20 of the researcher's posts). So "linked to delay" in the Milestone 8 score uses blocks_settling instead of speed. Limit: blocks_settling shows whether a post says a problem delays or stops settling, not how many days it took. Public posts cannot show which reasons go with the 7-day target; the researcher's survey will test which reasons go with delay.

## 25 Dec 2026: label_v2 run, what happened

- All 267 v1 posts were labelled again with label_v2 (data/labels/v2/). The v1 labels stay locked and unchanged.
- 41 of the 60 YouTube sample posts became not relevant under the stricter rule. Claude read every unused relevant YouTube comment as a replacement (90 posts, seed 42 order); 27 were relevant. The pool is now empty, so group C has 46 relevant posts, not 60.
- YS-00654 was taken out of the replacement pool before labelling because it is an example quote in the codebook (labelling it would be circular).
- Under the v2 relevance rule Claude marked G02 (YS-00437) not relevant: it reacts to the video. The researcher's first label (relevant, reason 3) is unchanged; this is now also a relevance disagreement.
- Similar posts were labelled the same way as the researcher's decided cases: "keeping track of who owes what" praise as 13 (like G15 and G18); money already paid in the app but held or slow to arrive (PS-00584, PS-01934, PS-01515) as 14 (like G16).
- Check failures: 18 on attempt 1, all from Claude saving 18 correct labels into the wrong YouTube replacement batch file (a batch boundary error); fixed by moving them, all passed on attempt 2. 0 rejected.
- The researcher's 10 new posts (data/golden/golden2_selected.csv: 4 Play Store, 3 settling-word store posts, 3 YouTube, none read or labelled before) are labelled on data/golden/label_10_posts.html. Claude found no file named label_20_posts.html, so the page was built new.

## 26 Dec 2026: Milestone 7, researcher test 2 (10 new posts)

- Claude labelled H01-H10 with label_v2 and locked them (data/labels/locked/golden2_v2_locked.jsonl) before opening the researcher's file.
- The researcher's file was saved by the web page to the Downloads folder; Claude copied it unchanged into data/golden/golden_labels_human_2.csv.
- Rule from the researcher: where the researcher said "not relevant", only the relevant field is compared. Test 1 was recounted with the same rule for the side-by-side table.
- Result (data/results/m7_human_agreement_table.csv), test 1 vs test 2: relevant 16/20 vs 8/10; main_reason 10/16 vs 7/9; stuck_step 5/16 vs 5/9; speed 16/16 vs 9/9 (all "not stated"); group_type 13/16 vs 8/9; blocks_settling 9/9 (new). Disagreements: data/results/m7_human2_disagreements.csv. No label was changed.

## 26 Dec 2026: Milestone 8 score changed (researcher)

Because blocks_settling has only 9 "yes", the score is: how common (group A, weighted to Splitwise's public rating mix) x closeness to settling (1-3) x how much the product can change it (1-3). Groups B and C and blocks_settling are shown beside the score, not multiplied. Only problem reasons are ranked; quick-settling reasons are shown separately; reasons with fewer than 10 group-A posts are "too few to rank". The 1-3 values are Claude's suggestions (reasons in data/results/m8_reason_table.csv), to be confirmed by the researcher. Results: data/results/m8_*.csv.

## 26 Dec 2026: 1-3 values confirmed; 7-day note (researcher)

- The researcher confirmed Claude's suggested 1-3 values for "close to settling" and "product can change it" (data/results/m8_reason_table.csv). They are no longer marked "to be confirmed".
- The ranking stays as it is. Note added to the Findings page and evidence log: the 7-day goal starts when an expense is added. "Paid plan blocks recording" and "Adding people or expenses takes effort" happen before that, so they are mostly outside the goal. The strongest problem inside the goal is "Balance confusing or doubted". The final choice comes after the survey and interviews.
- Evidence log correction 1 is worded as: a review of the output found the mistake (about 150, really 585) and the researcher approved the correction.
