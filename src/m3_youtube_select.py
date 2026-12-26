# Milestone 3: Claude's keep / leave-out decision for each candidate video with 10+ comments.
# Decisions were made by Claude reading each title and description; this file only records them.
import sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
v = pd.read_csv(ROOT / "data/raw/youtube_video_candidates.csv", encoding="utf-8-sig")
low = v[~(v.comment_count >= 10)].assign(decision="leave out", reason="fewer than 10 comments or comments off (not read)")
v = v[v.comment_count >= 10].reset_index(drop=True)

KEEP = {15: "roommate types incl. one tracking Splitwise", 18: "stingy (chindi) roommate", 49: "stingy (chindi) roommate",
        43: "how to split expenses of three people (Hindi)", 47: "how to split room food costs (Hindi)",
        44: "paying rent with roommates (may not be Indian)", 61: "bachelor renting in Bangalore (borderline: mostly rent)",
        62: "app to split trip expenses", 74: "friend not returning money (comedy)", 75: "friend not returning borrowed money (Hindi)",
        77: "friend not returning money (comedy)", 71: "recovering money lent to friends or relatives",
        81: "someone not returning money (borderline: general)", 99: "lending to friends and family (Tamil)",
        110: "lending to friends and family (Tamil)", 108: "friend borrowed money (Hindi)", 111: "loans to friends or relatives",
        113: "someone not returning borrowed money (borderline: general)", 115: "friend who always asks for money",
        220: "how to split expenses with friends", 217: "split costs with friends in Google Sheets (may not be Indian)",
        177: "Splitwise with a budgeting app (not Indian)", 184: "Splitwise on vacation", 187: "Indian alternative to Splitwise",
        189: "free Splitwise alternative (paywall)", 190: "Splitwise tutorial (Hindi)", 195: "Splitwise tutorial (Hindi)",
        197: "split travel costs with Splitwise", 198: "Splitwise for bills on travel", 199: "group shared expense calculator",
        200: "Splitwise tutorial (Malayalam; comments may be English)"}
GROUPS = {
 "legal notice, astrology, religious remedy or big loans; not everyday sharing": [63,64,66,67,69,70,72,73,76,79,82,83,84,85,86,87,88,89,90,92,93,94,96,98,103,106,112,116,117,118,119,120,121,122,123,125,126,127,129,130,131],
 "investing, P2P lending or loans as business": [65,68,78,80,97,105,109,114,124],
 "bill-paying entertainment, not Indian": [132,133,134,135,136,138,139,141,142,146,151,153,156,159,167],
 "Telugu or Kannada (outside English, Hindi, Hinglish, Tamil)": [91,102,128,170,176],
 "business partnership accounts": [32,42,53],
 "trip budget planning, not splitting": [201,202,203,205,206,207,208,209,211,212,213,214,215,216,218,219,154],
 "coding or app-building lesson": [175,183,185,196],
}
dec, why = [], []
for i in range(len(v)):
    if i in KEEP:
        dec.append("keep"); why.append(KEEP[i]); continue
    r = next((g for g, ids in GROUPS.items() if i in ids), "off topic: not about sharing or owing money between people")
    dec.append("leave out"); why.append(r)
v["decision"], v["reason"] = dec, why
out = pd.concat([v, low])
out.to_csv(ROOT / "data/raw/youtube_video_selection.csv", index=False, encoding="utf-8-sig")
k = v[v.decision == "keep"]
print("Read:", len(v), "| keep:", len(k), "| leave out:", (v.decision == "leave out").sum(), "| not read (<10 comments):", len(low))
print("Comments on kept videos (all years):", int(k.comment_count.sum()))
print(v[v.decision == "leave out"].reason.value_counts().to_string())
print()
for _, r in k.sort_values("comment_count", ascending=False).iterrows():
    print(f"{int(r.comment_count):>5} | {r.published} | {r.title[:75]} | {r.reason}")
