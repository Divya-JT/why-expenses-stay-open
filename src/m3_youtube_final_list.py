# Milestone 3: final YouTube video list (24 Dec 2026).
# Decisions recorded here were made by reading titles and descriptions (Claude) plus the researcher's removals.
# category: "splitting" (counts allowed) or "lending" (feelings and behaviour only, never counted for how common).
import sys
import pandas as pd
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
r1 = pd.read_csv(ROOT / "data/raw/youtube_video_selection.csv", encoding="utf-8-sig")
r2 = pd.read_csv(ROOT / "data/raw/youtube_video_candidates_round2.csv", encoding="utf-8-sig")
allv = pd.concat([r1, r2]).drop_duplicates("video_id").set_index("video_id")

REMOVED_BY_HAND = {"t9nzqcAHhnY": "The researcher removed: mostly about rent and brokers, not sharing expenses",
                    "keb9rXjh8eA": "The researcher removed: not Indian (Splitwise with a US budgeting app)",
                    "SahNqCRkzHU": "The researcher removed: may not be Indian; rent only"}
LENDING = ["zYeHJjIV3tI", "99PcQ_biXLg", "mXUfxZ76CCw", "euQxoM9i4Hw", "GYYwTB-EqzA", "vm8wpFLgjas",
           "stwPbeSh8Nk", "WJz_X0Uug1o", "3d9j92TlDA0", "iYFkAeLcebI", "yf_GxaUTVQk"]
ROUND1_SPLIT = ["K5Mtd_UzDx8", "W7hcdPgHp1s", "I6lt80GPCfk", "uQw0NbWb6jM", "jXU0B3CjLz8", "dbsiKbPgwHU",
                "OL3sFuIET40", "CmHUTrtvnRw", "yhgaR3pU-GE", "dowzxjPO1r8", "x6cp2diEzu8", "SaY1BTFDTa8",
                "SWrJIf7cXYk", "jhwRh2z_mr8", "-gQf9aOBAuE", "q199NnPCChk", "55LVUb506aE"]
# step 3: second look at videos with 1-9 comments (0-comment videos add nothing). Telugu/Kannada: none fit.
SECOND_LOOK = ["sFFHGB_INsY", "S5KTVZyShUI", "R5owjdFn1x0", "ZtCKHTrVhSo", "ahXLGVvYUN0", "v8h8aXfNDb8",
               "N_EcyszZ5Uw", "CT2WMEOfTs0", "Oe2zNTPGp5k", "Aso0Rjw8oQ0", "F54YpgYBWBg", "GzcpYaKl6tI",
               "wbtGgQk8aw8", "yXwaDK2RNbo", "yov3uaFzIRo", "Bb8_r24HH5A", "fU8aEBLb_Vw", "qTj7TxN7hfc",
               "7HuIMdPKWp4", "G5wuOg1_dXE", "iKCcYANK_zs", "eywe9NM1Ofc", "legbEsCW1H4", "t38dy2EmQno",
               "WHi__Fjxo1A", "clSeH-Vl1as", "23kRJa7NwhY", "KOdqttIW5_8", "HDJzu57B0SE", "FIBfRzzWFJY",
               "oRokkq4ERPg", "9sO9LCJtlR0", "JIKSR05jei8", "YX4C6wV3O6g"]
# step 4: round 2 searches, only videos that clearly fit
ROUND2 = ["ARLO2RESGfE", "dE0aT1JteUU", "WRTcD1usgMw", "gSnSwPPLT38", "JeyW7KcUz3w", "0XcvAKYRrAk",
          "k78wGw1yqlE", "Nxe-aA142kg", "LQEdQZMrSxY", "06KCEU5W1GA", "1h5kPDAahVY", "Zu-Br0M572s",
          "nqPfqW9s1bs", "H0frJNyw5YE", "Zl5SNP-AheA", "uvKShWQ8n6g"]
rows = []
for vid, cat, src in ([(v, "lending", "round 1") for v in LENDING] + [(v, "splitting", "round 1") for v in ROUND1_SPLIT]
                      + [(v, "splitting", "second look") for v in SECOND_LOOK] + [(v, "splitting", "round 2") for v in ROUND2]):
    a = allv.loc[vid]
    rows.append({"video_id": vid, "category": cat, "added_in": src, "title": a.title, "published": a.published,
                 "comment_count": a.comment_count})
final = pd.DataFrame(rows)
assert final.video_id.is_unique and not set(final.video_id) & set(REMOVED_BY_HAND)
final.to_csv(ROOT / "data/raw/youtube_videos_final.csv", index=False, encoding="utf-8-sig")
pd.DataFrame([{"video_id": k, "title": allv.loc[k].title, "reason": v} for k, v in REMOVED_BY_HAND.items()]).to_csv(
    ROOT / "data/raw/youtube_videos_removed_by_hand.csv", index=False, encoding="utf-8-sig")
print(final.groupby(["category", "added_in"]).agg(videos=("video_id", "size"), comments_all_years=("comment_count", "sum")).to_string())
print("\nRound 2 videos kept:")
for _, r in final[final.added_in == "round 2"].iterrows():
    print(f"  {int(r.comment_count):>4} | {r.title[:90]}")
