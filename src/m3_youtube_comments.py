# Milestone 3: collect public comments (and replies) from 2024-01-01 onward for videos in
# data/raw/youtube_videos_final.csv. No usernames or channel names are saved. Personal details hidden.
# Saves data/raw/youtube_comments.csv.
import re, sys
import pandas as pd
import youtube_api as yt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = yt.ROOT
START = "2024-01-01"
QUOTA_STOP = 9000   # stop well before the free daily limit of 10,000 (this run only)

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)
    text = re.sub(r"(?<![\w/])/?u/[A-Za-z0-9_-]{3,}", "[user]", text)
    text = re.sub(r"(?<!\w)@[^\s@]{2,}", "[user]", text)       # @mentions, incl. non-Latin names
    return text

videos = pd.read_csv(ROOT / "data/raw/youtube_videos_final.csv", encoding="utf-8-sig")
rows, problems = [], []
def add(c, vid, cat, is_reply):
    s = c["snippet"]
    rows.append({"video_id": vid, "category": cat, "comment_id": c["id"], "is_reply": is_reply,
                 "date": s["publishedAt"][:10], "likes": s.get("likeCount", 0),
                 "text": hide_personal(s.get("textOriginal") or s.get("textDisplay") or "")})

for _, v in videos.iterrows():
    if yt.UNITS_USED > QUOTA_STOP:
        problems.append("quota stop reached"); break
    token = None
    while True:
        params = dict(part="snippet,replies", videoId=v.video_id, maxResults=100, textFormat="plainText", order="time")
        if token: params["pageToken"] = token
        try:
            r = yt.call("commentThreads", cost=1, **params)
        except yt.ApiError as e:
            problems.append(f"{v.video_id}: {e}"); break
        for t in r.get("items", []):
            top = t["snippet"]["topLevelComment"]
            add(top, v.video_id, v.category, False)
            inline = t.get("replies", {}).get("comments", [])
            if t["snippet"].get("totalReplyCount", 0) > len(inline):
                rt = None
                while True:
                    p = dict(part="snippet", parentId=top["id"], maxResults=100, textFormat="plainText")
                    if rt: p["pageToken"] = rt
                    try:
                        rr = yt.call("comments", cost=1, **p)
                    except yt.ApiError as e:
                        problems.append(f"replies {top['id']}: {e}"); break
                    for c in rr.get("items", []): add(c, v.video_id, v.category, True)
                    rt = rr.get("nextPageToken")
                    if not rt: break
            else:
                for c in inline: add(c, v.video_id, v.category, True)
        token = r.get("nextPageToken")
        if not token: break

df = pd.DataFrame(rows).drop_duplicates("comment_id")
print("Comments fetched (all years):", len(df))
df = df[df["date"] >= START].reset_index(drop=True)
df.to_csv(ROOT / "data/raw/youtube_comments.csv", index=False, encoding="utf-8-sig")
print("Saved from 2024 onward:", len(df), "| quota units used:", yt.UNITS_USED)
print(df.groupby("category").agg(comments=("comment_id", "size"), videos=("video_id", "nunique")).to_string())
for p in problems: print("Problem:", p)
