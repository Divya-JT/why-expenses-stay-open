# Extra evidence - Google Pay: up to 5 YouTube searches for Google Pay split bill / group expense videos (India).
# Saves data/raw/gpay_youtube_candidates.csv. Channel names not saved.
import sys
import pandas as pd
import youtube_api as yt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = yt.ROOT
QUERIES = [("google pay split bill feature", "en"), ("google pay split expense group how to use", "en"),
           ("google pay me bill split kaise kare", "hi"), ("गूगल पे स्प्लिट बिल", "hi"),
           ("google pay split bill tamil", "ta")]
seen = set(pd.read_csv(ROOT / "data/raw/youtube_video_candidates.csv", encoding="utf-8-sig").video_id) | \
       set(pd.read_csv(ROOT / "data/raw/youtube_video_candidates_round2.csv", encoding="utf-8-sig").video_id)
rows = []
for q, lang in QUERIES:
    r = yt.call("search", cost=100, part="snippet", q=q, type="video", regionCode="IN", relevanceLanguage=lang, maxResults=25)
    for it in r.get("items", []):
        rows.append({"video_id": it["id"]["videoId"], "query": q, "title": it["snippet"]["title"],
                     "published": it["snippet"]["publishedAt"][:10]})
    print(q, len(r.get("items", [])))
v = pd.DataFrame(rows).groupby("video_id", as_index=False).agg(title=("title", "first"), published=("published", "first"),
                                                               queries=("query", lambda x: " | ".join(sorted(set(x)))))
v["seen_before"] = v.video_id.isin(seen)
stats = {}
ids = list(v.video_id)
for i in range(0, len(ids), 50):
    r = yt.call("videos", cost=1, part="statistics,snippet", id=",".join(ids[i:i + 50]))
    for it in r.get("items", []):
        s = it.get("statistics", {})
        stats[it["id"]] = {"comment_count": int(s["commentCount"]) if "commentCount" in s else None,
                           "description_start": (it["snippet"].get("description") or "")[:150].replace("\n", " ")}
v = v.join(pd.DataFrame.from_dict(stats, orient="index"), on="video_id").sort_values("comment_count", ascending=False)
v.to_csv(ROOT / "data/raw/gpay_youtube_candidates.csv", index=False, encoding="utf-8-sig")
print("Unique videos:", len(v), "| units:", yt.UNITS_USED)
for _, r in v[v.comment_count >= 1].iterrows():
    print(f"{r.video_id}|{int(r.comment_count)}|seen={r.seen_before}|{r.title[:85]}|| {str(r.description_start)[:70]}")
