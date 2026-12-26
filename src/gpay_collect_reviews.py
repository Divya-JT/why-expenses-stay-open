# Extra evidence - Google Pay (the researcher, 24 Dec 2026). The project stays on Splitwise; never mixed into Splitwise counts.
# Collects up to 10,000 newest public Play Store reviews (India, English) per star rating for Google Pay,
# only from 2024-01-01 onward, skipping reviews already in three_app_reviews.csv.
# Goes slowly (1.5 s between requests) and stops if Google Play keeps refusing.
# Reviewer names are never saved. Same personal-detail hiding as compare_three_apps.py.
import re, sys, time
from pathlib import Path
import pandas as pd
from google_play_scraper import reviews, Sort

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
APP_ID = "com.google.android.apps.nbu.paisa.user"
START, PER_STAR = "2024-01-01", 10000

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)
    return text

have = set(pd.read_csv(ROOT / "data/raw/three_app_reviews.csv", encoding="utf-8-sig", usecols=["id"])["id"])
rows, refused = [], False
for star in [1, 2, 3, 4, 5]:
    token, new, oldest = None, 0, "9999"
    while new < PER_STAR and oldest >= START:
        batch, fails = None, 0
        while fails < 3:
            try:
                batch, token = reviews(APP_ID, lang="en", country="in", sort=Sort.NEWEST, count=200,
                                       filter_score_with=star, continuation_token=token)
                break
            except Exception as error:
                fails += 1
                print("  refused or failed:", type(error).__name__, "- waiting 30 s", flush=True)
                time.sleep(30)
        if fails == 3:
            refused = True; print("  Google Play kept refusing. Stopping.", flush=True); break
        if not batch:
            break
        for r in batch:
            d = str(r["at"])[:10]
            oldest = min(oldest, d)
            if d >= START and r["reviewId"] not in have:
                rows.append({"app": "Google Pay", "id": r["reviewId"], "star": r["score"], "date": d,
                             "text": hide_personal(r["content"] or "")})
                have.add(r["reviewId"]); new += 1
        if token is None or token.token is None:
            break
        time.sleep(1.5)
    print(f"Google Pay {star} star: new {new}, oldest seen {oldest}", flush=True)
    if refused:
        break

df = pd.DataFrame(rows, columns=["app", "id", "star", "date", "text"])
df.insert(0, "role", "extra evidence - Google Pay")
df.to_csv(ROOT / "data/raw/gpay_reviews_extra.csv", index=False, encoding="utf-8-sig")
print("Saved new Google Pay reviews:", len(df), "| stopped because of refusals:", refused)
