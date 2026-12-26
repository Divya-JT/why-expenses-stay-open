# How to update the results, the website and the evidence log

You can do this without Claude. Every number on the website and in the evidence log is read from the files in `data/results/`. If a result changes, run the steps below and everything is rebuilt.

## Before you start

1. Open the project folder in VS Code: the `Final` folder.
2. Open a terminal: menu **Terminal > New Terminal**.
3. Type each command below exactly, then press Enter. Wait until it finishes before typing the next one.

## If you changed a 1 to 3 value (close to settling, or product can change it)

1. Open `src/m8_rank.py`.
2. Find the block that starts with `VALUES = {`.
3. Each reason has two numbers, for example `(1, 2, ...)`: the first is "close to settling" and the second is "product can change it". Change the number, keep the comma, and save the file.
4. Run the three steps under "Rebuild everything".
5. Add one line to `docs/decisions.md` saying what you changed, the date and why.

## Rebuild everything

Run these in order:

```
.venv\Scripts\python.exe src\m8_rank.py
.venv\Scripts\python.exe src\m8_profile.py
.venv\Scripts\python.exe src\m8_answers.py
.venv\Scripts\python.exe src\m11_survey.py
.venv\Scripts\python.exe src\m10_evidence_log.py
.venv\Scripts\python.exe src\m9_build_site.py
.venv\Scripts\python.exe src\m12_evidence_pdf.py
```

What each one does:
- `m8_rank.py`: weighting, score, ranking, the leave-one-out test and the 1,000 resamples.
- `m8_profile.py`: the counts behind the nine answers.
- `m8_answers.py`: the nine answers. The answer text is typed inside this file; if a count in it changes, edit the sentence there.
- `m9_build_site.py`: rebuilds every page in `site/`.
- `m11_survey.py`: counts the survey replies in `data/survey/responses.csv`.
- `m10_evidence_log.py`: rebuilds `docs/evidence_log.md`. Run it before `m9_build_site.py`.
- `m12_evidence_pdf.py`: saves `AI_Evidence_Log.pdf` for uploading.

New survey replies: replace `data/survey/responses.csv` with the newest download. New interviews: edit `docs/interviews_section.md`. Then run the steps above.

## Check the website

1. Open the folder `site` in File Explorer.
2. Double-click `index.html`. It opens in your browser.
3. Click every page in the menu at the top. On "Browse evidence", try a filter. On "Try it", press "Load an example", then "Check answer"; it should say PASS.

## Make a new site.zip (only when you want to share or publish)

```
.venv\Scripts\python.exe -c "import shutil; shutil.make_archive('site', 'zip', '.', 'site')"
```

This makes `site.zip` with the `site` folder inside. Do not publish it until you are sure.

## Things not to do

- Do not edit anything in `data/labels/locked/`. Those are the locked labels.
- Do not change the numbers on the website by hand. Change the source and rebuild.
- Do not share the full backup zip or anything in `data/`: it contains raw posts. Only the `site` folder is safe to share.
- Never open, show or share the `.env` file. It holds the YouTube key.
