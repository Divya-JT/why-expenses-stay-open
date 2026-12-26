# Codebook (approved by the researcher, 25 Dec 2026; rules updated for label_v2 the same day)

Built from reading 120 posts (50 YouTube splitting comments, 70 Splitwise store reviews). Changes from the draft are in docs/decisions.md. Every quote is copied word for word from data/clean/clean_posts.csv (post ID in brackets).

Q = usually settles quickly. S = usually stays open. B = either.

## Reasons (main_reason, second_reason)

| # | Reason | Meaning | Use when | Do not use when | Quotes |
|---|---|---|---|---|---|
| 1 | Paid plan blocks recording (S) | Daily limit, ads or subscription stop people adding expenses | The limit, ads or price stopped or slowed adding expenses | Price mentioned only in passing | "the free version has now completely lost any functionality as you can only input 3 expenses per day" (PS-01522); "The whole point is to add everything individually on the go." (PS-02173) |
| 2 | Paid outside the app (B) | The app only records; money moves by UPI, Venmo, cash | How money actually moves, or in-app payment failing; also paying back through rent or another bill | Only the balance amount is discussed; money already paid in the app but held or slow to withdraw (use 14) | "So this actually doesn't pay anyone, it only makes a record of a payment that happens outside of splitwise." (YS-00629); "better to split with this app and then pay each other with venmo or something else after." (PS-01794) |
| 3 | Balance confusing or doubted (S) | People do not understand or trust the amount shown | Doubt about the math, unclear netting, worry about who changed entries | Disagreement about the split rule (use 11) | "it says I owe my bf 15$ and he owes me 70$?" (PS-02410); "It show i have to pay 2700 but  when I calculate it comes 2300 rs" (AS-00072) |
| 4 | Only the whole balance can be settled (S) | People want to pay or mark single expenses, not the full total | Asking to settle or mark individual expenses | General payment complaints (use 2) | "I want to be able to pay individual expenses, mark them as paid, not mark the entire balance as paid." (PS-01860); "one essential feature that's missing is the ability to mark individual expenses as paid." (PS-02870) |
| 5 | Awkward to ask (S) | The person owed feels bad asking, so money stays unpaid | Reluctance or embarrassment stops asking | The ower delays (use 6) | "udhari paiso ko bar bar magne achchha mahsus na karne ke vaje se apna paisa duba jate hai" (YS-00346); "This would avoid so many awkward money conversations." (YS-00556) |
| 6 | Ower keeps postponing (S) | The person who owes says "next time" or never returns | The ower delays, forgets or avoids | The same person always pays first (use 10) | "i tell her to pay electricity bill she says do pay this time i will do next time" (YS-00258); "my roomate takes money from me and never returns" (YS-00382) |
| 7 | Small amounts: count or let go (B) | Clash between tracking every rupee and letting small sums go | Debate about counting small amounts, "chindi" | Large amounts; how to split (use 11) | "even 5 rupees she divides into 2.50 rupees and told me to send it in Google pay" (YS-00404); "jab aap chhote amt  rupya ka chindipana krte ho ...to baat sirf paise ki nhi usse bhot aage ki hoti hai" (YS-00244) |
| 8 | Pay your own share now (Q) | Everyone pays their part at once or keeps exact accounts | Paying immediately or exactly to avoid fights | Taking turns (use 9) | "That's why whenever I go out with my friends, everyone pay for what they ordered" (YS-00691); "आज तक हम लोगों में लड़ाई नहीं हुई क्यों लड़ाई पैसे की वजह से ही होती है" (YS-00372) |
| 9 | Taking turns, evening out (Q) | Friends alternate paying, so balances even out without settling | "This time me, next time you", no hisab | One-sided paying (use 10) | "Jiske paas Paisa hota h uska kharcha hota h" (YS-00421); "Means you often don't have to exchange any money at all as I try and even out with friends and family." (PS-07270) |
| 10 | Same person always pays (S) | One person keeps paying first and feels used | One-sided paying | Fair turn-taking (use 9) | "jab bar bar apni taraf Se Hi खर्चा होता है और दूसरी तरफ bas  दोस्ती के नाम पर चुना लगाते रहते Hain" (YS-00306); "Is situation me hmesha Maine hi Bill bhara h" (YS-00654) |
| 11 | No agreement on what is shared or how to split (S) | The group never agreed what counts as shared (treats, groceries) or the split rule (equal, by use, by income) | Arguments about split rules, treats later charged, things used but never recorded | Doubt about the app's math (use 3) | "If I ate one slice of pizza then I will pay for one slice only. Why divide equally then?" (PS-02490); "phel kisi ko kuch offer Krna aur mna krne k bad bi dena ànd then u r adding it" (YS-00453); "jo me kharid ke lau kuch bhi to bina puchehi kha lete he" (YS-00374) |
| 12 | Adding people or expenses takes effort (S) | Members missing, late joiners, non-users, or one person must enter everything | Trouble adding people or entering expenses (not price) | The paid plan is the cause (use 1) | "there isn't a convenient option for members who joined late to be included in group expenses" (PS-02515); "Extremely hard to split a receipt across multiple people. one person needs to do everything." (PS-01778) |
| 13 | App does the math, so it settles (Q) | Clear tracking makes settling easy | The post says the app made settling simple | Praise with no settling | "My friends and I used it during our recent trip and all are dues were kept perfectly calculated and settled!!!" (PS-02642); "you can track who paid for each item and it sorts it all out for you." (PS-02759) |
| 14 | Other | Relevant, but no reason above fits | The post gives a reason and nothing above fits | Any reason above fits; short praise with no reason (main_reason "not stated") | — |

If more than 10% of labelled posts are "Other", the AI must tell the researcher.

## Rules added for label_v2 (the researcher, 25 Dec 2026)

- Relevant needs a real experience, habit or problem of sharing expenses, or of using the app for it. Jokes, opinions and reactions to a video are not relevant.
- Short praise with no reason: main_reason "not stated", not "Other".
- New field blocks_settling (yes, no, not stated): yes only if the post shows the problem delays or stops people from settling.

## How to choose between similar reasons

- 1 or 12: is the paid plan the cause? Then 1. Any other effort to add people or expenses: 12.
- 2 or 4: how money moves: 2. Wanting to settle single expenses instead of the total: 4.
- 3 or 11: doubts the app's numbers: 3. Disagrees with the group's split rule or what counts as shared: 11.
- 5 or 6: the person owed holds back from asking: 5. The person who owes delays: 6.
- 6 or 10: about the ower's delay: 6. About one person always paying first: 10.
- 7 or 11: about small amounts specifically: 7. About the split rule in general: 11.
- 8, 9 or 13: pay at once or exactly: 8. Take turns, no exact settling: 9. The app's tracking made it easy: 13.
- 9 or 10: fair alternation: 9. One-sided: 10.

## Steps (stuck_step)

1. agreed what to share
2. recorded
3. balance understood and trusted
4. someone asks or decides to pay
5. paid
6. marked as settled

Also: "settled without trouble" (only if the post says the money was settled easily) and "not stated".

The step is what the person was trying to do when the problem happened. Wrong amount = balance understood and trusted. Cannot add an expense = recorded.

Typical links (a guide, not a rule): 11 -> agreed what to share; 1, 12 -> recorded; 3, 4 -> balance understood and trusted; 5, 6, 10 -> someone asks or decides to pay; 2 -> paid or marked as settled; 8, 9, 13 -> settled without trouble.
