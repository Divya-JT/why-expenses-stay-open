# Why shared expenses stay open: AI discovery engine

A student project about one question: why do shared expenses stay unpaid for days or weeks, even when everyone can see the balance and paying is easy? The product studied is Splitwise.

Not affiliated with Splitwise or any other app named here.

## How it works

1. Python collects public app reviews and YouTube comments, removes repeats and cleans the text.
2. AI reads each sampled post and writes one label with an exact quote (`prompts/label_v2.md`).
3. Python checks every label: the quote must be found word for word in the post, and every answer must be on the allowed list (`src/check_labels.py`).
4. A person labels 30 posts to test the AI. Agreement and mistakes are in the evidence log.
5. Python counts, weights and ranks the reasons (`src/m8_rank.py`).
6. The website is built from the results (`src/m9_build_site.py`).

## What is here

| folder | contents |
|---|---|
| `site/` | the finished website |
| `src/` | the Python code |
| `prompts/` | the labelling instructions given to the AI, both versions |
| `docs/` | evidence log, codebook, decisions, how to update |

## The scripts, in the order they were used

| step | files in `src/` |
|---|---|
| 1. Compare three apps | `compare_three_apps.py`, `m1_*`, `m2_*` |
| 2. Collect and clean posts | `m3_*`, `youtube_api.py` |
| 3. Extra Google Pay evidence, never mixed into the Splitwise counts | `gpay_*` |
| 4. Draw posts for finding themes | `m4_*` |
| 5. Draw the sample and the human test posts | `m5_*` |
| 6. Save, check and lock the AI labels | `m6_*`, `check_labels.py` |
| 7. Test the AI against itself and a person | `m7_*` |
| 8. Weight, rank and answer the questions | `m8_*` |
| 9. Build the website, survey counts and evidence log | `m9_*`, `m10_*`, `m11_*`, `m12_*` |

The collected posts, the survey replies and the keys are not in this repository. The scripts therefore need your own collected data to run again. The labelled posts used for the findings can be read on the website.

## Who did what

- **The researcher** chose the product, approved and changed the themes, labelled 30 test posts by hand, corrected the labelling rules, confirmed the scoring values, and ran the survey and interviews.
- **AI (Claude)** suggested themes, labelled the posts under those rules, and helped write the code and text.
- **Python** checked every quote and did all the counting.
