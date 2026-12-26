# Milestone 3: collect more Splitwise reviews for star ratings whose oldest collected review
# is after 1 January 2024 (because of the 2,000 limit). Asked for by the researcher on 24 Dec 2026.
# Same settings, personal-detail hiding and word rules as compare_three_apps.py (copied exactly).
# Keeps paging newest-first until a review older than 2024-01-01 is reached.
# Saves data/raw/splitwise_topup.csv (only reviews not already in three_app_reviews.csv).
import re, sys, time
from pathlib import Path
import pandas as pd
from google_play_scraper import reviews, Sort

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
APP_ID = "com.Splitwise.SplitwiseMobile"
CUTOFF = "2024-01-01"

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)
    return text

SHARED = re.compile(r"\bsplit(?:s|ting|ted)?\b(?!\s*wise)|\b(?:shared?|group|common) (?:expenses?|bills?|costs?)\b"
                    r"|\b(?:room|flat|house) ?mates?\b|\bwho owes\b|\bowes? (?:me|us|you|him|her|them|who)\b|\bsettle up\b"
                    r"|\b(?:trips?|friends?)\b.{0,60}\bexpenses?\b|\bexpenses?\b.{0,60}\b(?:trips?|friends?)\b", re.I)
SETTLE = re.compile(r"\bsettl(?:e|es|ed|ing|ement)\b|\bow(?:e|es|ed|ing)\b|\b(?:pay|paid|paying) (?:me |us |them )?back\b"
                    r"|\bmark(?:ed)? (?:it )?(?:as )?paid\b|\bremind(?:er|ers|ing)?\b|\bpending\b|\bnot paid\b|\bsimplif", re.I)

old = pd.read_csv(ROOT / "data/raw/three_app_reviews.csv", encoding="utf-8-sig")
sw = old[old["app"] == "Splitwise"]
stars = [s for s, d in sw.groupby("star")["date"].min().items() if d > CUTOFF]
print("Star ratings to top up:", stars)

rows = []
for star in stars:
    token, got, oldest = None, 0, "9999"
    while oldest >= CUTOFF:
        batch = None
        for attempt in range(3):
            try:
                batch, token = reviews(APP_ID, lang="en", country="in", sort=Sort.NEWEST,
                                       count=200, filter_score_with=star, continuation_token=token)
                break
            except Exception as error:
                print("  waiting and trying again:", type(error).__name__)
                time.sleep(5)
        if not batch:
            break
        for r in batch:   # reviewer names are never saved
            rows.append({"app": "Splitwise", "id": r["reviewId"], "star": r["score"],
                         "date": str(r["at"])[:10], "text": hide_personal(r["content"] or "")})
        got += len(batch)
        oldest = min(oldest, min(str(r["at"])[:10] for r in batch))
        if token is None or token.token is None:
            print("  store returned no more reviews")
            break
        time.sleep(0.5)
    print(f"Splitwise {star} star: fetched {got}, oldest {oldest}", flush=True)

new = pd.DataFrame(rows, columns=["app", "id", "star", "date", "text"]).drop_duplicates("id")
new = new[~new["id"].isin(old["id"])].reset_index(drop=True)
new["shared_expense"] = new["text"].str.contains(SHARED)
new["settling"] = new["shared_expense"] & new["text"].str.contains(SETTLE)
new["low_star"] = new["star"] <= 2
new.to_csv(ROOT / "data/raw/splitwise_topup.csv", index=False, encoding="utf-8-sig")
print("New reviews saved:", len(new))
