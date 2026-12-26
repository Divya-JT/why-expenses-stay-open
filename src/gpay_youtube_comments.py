# Extra evidence - Google Pay: comments (2024+) from YouTube videos Claude selected as clearly about
# Google Pay's split bill / group expense feature (English, Hindi, Tamil). No usernames saved.
import re, sys
import pandas as pd
import youtube_api as yt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = yt.ROOT
KEEP = ["yOi8euKT8UA", "pMZi4xlc8Xc", "H0v1bHZWkzg", "_nR8m2pqF78", "jP4pxGckpzY", "s79wOBy0njY", "CT2WMEOfTs0",
        "HnbW-5kiIEo", "qfs0coHxm6I", "SzCd3aDFd8o", "kOspuWPEFco", "CSH882Zlih8", "ciMptv6K7MQ", "u-FyE8YJk-8",
        "OfmjfZnmvwI", "eZS1PGB21jc", "nxxGsO8OGxQ", "xC1CvAaq7nA", "qpaQzTdiqD0", "w7uN1DdQ5dY", "8iXqjTNduMI",
        "hMbMhu3TdE0", "BFGBg8gaHk0", "ODtS50YL66E", "xyIsm_g1_ME", "mgdUOMUuGeY", "iSmgpmQvMVw", "QlDhk0Lg7OU"]
cand = pd.read_csv(ROOT / "data/raw/gpay_youtube_candidates.csv", encoding="utf-8-sig")
cand["decision"] = cand.video_id.map(lambda v: "keep" if v in KEEP else "leave out")
cand["reason"] = cand.decision.map({"keep": "clearly about Google Pay split bill / group feature",
                                    "leave out": "general GPay tricks, other feature, Malayalam/Telugu, or no comments"})
cand.to_csv(ROOT / "data/raw/gpay_youtube_selection.csv", index=False, encoding="utf-8-sig")

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)
    text = re.sub(r"(?<!\w)@[^\s@]{2,}", "[user]", text)
    return text

rows = []
for vid in KEEP:
    token = None
    while True:
        p = dict(part="snippet,replies", videoId=vid, maxResults=100, textFormat="plainText")
        if token: p["pageToken"] = token
        try:
            r = yt.call("commentThreads", cost=1, **p)
        except yt.ApiError as e:
            print("problem", vid, e); break
        for t in r.get("items", []):
            for c, is_reply in [(t["snippet"]["topLevelComment"], False)] + [(x, True) for x in t.get("replies", {}).get("comments", [])]:
                s = c["snippet"]
                rows.append({"role": "extra evidence - Google Pay", "video_id": vid, "comment_id": c["id"],
                             "is_reply": is_reply, "date": s["publishedAt"][:10],
                             "text": hide_personal(s.get("textOriginal") or s.get("textDisplay") or "")})
        token = r.get("nextPageToken")
        if not token: break
df = pd.DataFrame(rows).drop_duplicates("comment_id")
print("fetched all years:", len(df))
df = df[df.date >= "2024-01-01"].reset_index(drop=True)
df.to_csv(ROOT / "data/raw/gpay_youtube_comments.csv", index=False, encoding="utf-8-sig")
print("saved 2024+:", len(df), "| units:", yt.UNITS_USED)
