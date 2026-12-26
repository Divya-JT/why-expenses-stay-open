# Compares public Play Store reviews of Splitwise, Google Pay and PhonePe.
# Before the first run, type this in the VS Code terminal:
#     python -m pip install google-play-scraper pandas
# Then run this file. It creates three_app_reviews.csv in the same folder.

import sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # so emojis do not cause an error on Windows
OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "three_app_reviews.csv"

import re, time
import pandas as pd
from google_play_scraper import reviews, Sort

APPS = {
    "Splitwise": "com.Splitwise.SplitwiseMobile",
    "Google Pay": "com.google.android.apps.nbu.paisa.user",
    "PhonePe": "com.phonepe.app",
}
PER_STAR = 2000   # newest reviews for each star rating, for each app

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)            # emails and UPI IDs
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)  # phone and long ID numbers
    return text

rows = []
for app, app_id in APPS.items():
    for star in [1, 2, 3, 4, 5]:
        token, got = None, 0
        while got < PER_STAR:
            batch = None
            for attempt in range(3):
                try:
                    batch, token = reviews(app_id, lang="en", country="in", sort=Sort.NEWEST,
                                           count=200, filter_score_with=star, continuation_token=token)
                    break
                except Exception as error:
                    print("  waiting and trying again:", type(error).__name__)
                    time.sleep(5)
            if not batch:
                break
            for r in batch:   # reviewer names are never saved
                rows.append({"app": app, "id": r["reviewId"], "star": r["score"],
                             "date": str(r["at"])[:10], "text": hide_personal(r["content"] or "")})
            got += len(batch)
            if token is None or token.token is None:
                break
            time.sleep(0.5)
        print(app, star, "star:", got, flush=True)

df = pd.DataFrame(rows, columns=["app", "id", "star", "date", "text"]).drop_duplicates("id").reset_index(drop=True)
print("Total reviews collected:", len(df))
if df.empty:
    sys.exit("No reviews were collected. Check your internet connection and run the file again.")

# Does the review talk about sharing expenses? And about settling them?
SHARED = re.compile(r"\bsplit(?:s|ting|ted)?\b(?!\s*wise)|\b(?:shared?|group|common) (?:expenses?|bills?|costs?)\b"
                    r"|\b(?:room|flat|house) ?mates?\b|\bwho owes\b|\bowes? (?:me|us|you|him|her|them|who)\b|\bsettle up\b"
                    r"|\b(?:trips?|friends?)\b.{0,60}\bexpenses?\b|\bexpenses?\b.{0,60}\b(?:trips?|friends?)\b", re.I)
SETTLE = re.compile(r"\bsettl(?:e|es|ed|ing|ement)\b|\bow(?:e|es|ed|ing)\b|\b(?:pay|paid|paying) (?:me |us |them )?back\b"
                    r"|\bmark(?:ed)? (?:it )?(?:as )?paid\b|\bremind(?:er|ers|ing)?\b|\bpending\b|\bnot paid\b|\bsimplif", re.I)

df["shared_expense"] = df["text"].str.contains(SHARED)
df["settling"] = df["shared_expense"] & df["text"].str.contains(SETTLE)
df["low_star"] = df["star"] <= 2

table = df.groupby("app").agg(reviews_read=("id", "size"), about_shared_expenses=("shared_expense", "sum"),
                              about_settling=("settling", "sum"))
table["shared_and_low_star"] = df[df["shared_expense"] & df["low_star"]].groupby("app").size()
table["shared_%"] = (100 * table["about_shared_expenses"] / table["reviews_read"]).round(1)
table = table.fillna(0).sort_values("about_settling", ascending=False)
df.to_csv(OUT, index=False, encoding="utf-8-sig")
print()
print(table.to_string())

for app in table.index:
    print("\n=====", app, "=====")
    for t in df[(df["app"] == app) & df["settling"]]["text"].head(8):
        print("-", t[:250])

print("\nDone. Send this file to Claude:", OUT)
