# Milestone 3, round 2 of YouTube search (the researcher, 24 Dec 2026): 12 searches.
# Saves data/raw/youtube_video_candidates_round2.csv (only videos not seen in round 1). Channel names not saved.
import sys
import pandas as pd
import youtube_api as yt
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = yt.ROOT
QUERIES = [
    ("who pays on a friends trip india", "en", "trips"),
    ("friends trip mein paise kaun dega", "hi", "trips"),
    ("friends fighting over trip money", "en", "trips"),
    ("trip ke baad hisab dosto ka jhagda", "hi", "trips"),
    ("hostel roommates sharing kharcha", "hi", "flatmates"),
    ("PG roommates expenses split hindi", "hi", "flatmates"),
    ("couple splitting expenses 50 50 india", "en", "couple"),
    ("pati patni kharcha 50 50", "hi", "couple"),
    ("office lunch bill split colleagues", "en", "colleagues"),
    ("office colleagues treat bill kaun dega", "hi", "colleagues"),
    ("நண்பர்கள் செலவு பகிர்வு பயணம்", "ta", "trips"),
    ("roommate selavu share tamil", "ta", "flatmates"),
]
seen = set(pd.read_csv(ROOT / "data/raw/youtube_video_candidates.csv", encoding="utf-8-sig")["video_id"])
rows = []
for q, lang, topic in QUERIES:
    try:
        r = yt.call("search", cost=100, part="snippet", q=q, type="video", regionCode="IN", relevanceLanguage=lang, maxResults=25)
    except yt.ApiError as e:
        print("search failed:", q, e); continue
    for it in r.get("items", []):
        rows.append({"video_id": it["id"]["videoId"], "query": q, "topic": topic,
                     "title": it["snippet"]["title"], "published": it["snippet"]["publishedAt"][:10]})
    print(f"{q}: {len(r.get('items', []))}")
v = pd.DataFrame(rows)
v = v.groupby("video_id", as_index=False).agg(title=("title", "first"), published=("published", "first"),
        topic=("topic", lambda x: ";".join(sorted(set(x)))), queries=("query", lambda x: " | ".join(sorted(set(x)))))
v = v[~v.video_id.isin(seen)]
stats = {}
ids = list(v.video_id)
for i in range(0, len(ids), 50):
    r = yt.call("videos", cost=1, part="statistics,snippet", id=",".join(ids[i:i + 50]))
    for it in r.get("items", []):
        s, sn = it.get("statistics", {}), it["snippet"]
        stats[it["id"]] = {"comment_count": int(s["commentCount"]) if "commentCount" in s else None,
                           "view_count": int(s.get("viewCount", 0)),
                           "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "not stated",
                           "description_start": (sn.get("description") or "")[:200].replace("\n", " ")}
v = v.join(pd.DataFrame.from_dict(stats, orient="index"), on="video_id").sort_values("comment_count", ascending=False)
v.to_csv(ROOT / "data/raw/youtube_video_candidates_round2.csv", index=False, encoding="utf-8-sig")
print("New videos:", len(v), "| with 1+ comments:", (v.comment_count >= 1).sum(), "| units:", yt.UNITS_USED)
for _, r in v[v.comment_count >= 1].iterrows():
    print(f"{r.video_id}|{int(r.comment_count)}|{r.topic}|{r.title[:85]}|| {str(r.description_start)[:70]}")
