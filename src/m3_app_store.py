# Milestone 3: Splitwise reviews from Apple's public App Store review feed (India).
# Public RSS feed, no login. Up to 10 pages of 50. Saves data/raw/app_store_reviews.csv.
# Reviewer names are never saved. Same personal-detail hiding as compare_three_apps.py.
import json, re, sys, time, urllib.request
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
APP_ID = "458023433"  # Splitwise on the App Store

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)
    return text

rows, app_name = [], None
for page in range(1, 11):
    url = f"https://itunes.apple.com/in/rss/customerreviews/page={page}/id={APP_ID}/sortby=mostrecent/json"
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            feed = json.load(resp)["feed"]
    except Exception as error:
        print("page", page, "failed:", type(error).__name__)
        break
    entries = feed.get("entry", [])
    if isinstance(entries, dict):
        entries = [entries]
    reviews = [e for e in entries if "im:rating" in e]   # the first entry can be the app itself
    for e in entries:
        if "im:rating" not in e and app_name is None:
            app_name = e.get("im:name", {}).get("label")
    print("page", page, "reviews:", len(reviews))
    if not reviews:
        break
    for e in reviews:
        text = (e.get("title", {}).get("label", "") + ". " + e.get("content", {}).get("label", "")).strip()
        rows.append({"app": "Splitwise", "id": "ios-" + e["id"]["label"], "star": int(e["im:rating"]["label"]),
                     "date": e.get("updated", {}).get("label", "")[:10], "text": hide_personal(text)})
    time.sleep(1)

print("App in feed:", app_name)
df = pd.DataFrame(rows, columns=["app", "id", "star", "date", "text"]).drop_duplicates("id")
df.to_csv(ROOT / "data/raw/app_store_reviews.csv", index=False, encoding="utf-8-sig")
print("App Store reviews saved:", len(df))
if len(df):
    print(df.groupby("star").size().to_string()); print("dates:", df.date.min(), "to", df.date.max())
