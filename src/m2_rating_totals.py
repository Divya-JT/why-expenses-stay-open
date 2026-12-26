# Milestone 2: public rating totals (star histogram) for each app, from the Play Store listing (India).
from pathlib import Path
import pandas as pd
from google_play_scraper import app as app_info

ROOT = Path(__file__).resolve().parent.parent
APPS = {"Splitwise": "com.Splitwise.SplitwiseMobile",
        "Google Pay": "com.google.android.apps.nbu.paisa.user",
        "PhonePe": "com.phonepe.app"}
rows = []
for name, app_id in APPS.items():
    info = app_info(app_id, lang="en", country="in")
    h = info["histogram"]  # counts for 1..5 stars
    total = sum(h)
    rows.append({"app": name, "star1": h[0], "star2": h[1], "star3": h[2], "star4": h[3], "star5": h[4],
                 "total_ratings": total, "low_star_%": round(100 * (h[0] + h[1]) / total, 1) if total else None,
                 "average": round(info["score"], 2) if info["score"] else None})
out = pd.DataFrame(rows)
out.to_csv(ROOT / "data/results/m2_public_rating_totals.csv", index=False)
print(out.to_string(index=False))
