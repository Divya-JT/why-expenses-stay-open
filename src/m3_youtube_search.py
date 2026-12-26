# Milestone 3: search YouTube (India) for videos about splitting expenses, flatmates, trips with friends,
# lending money to friends and Splitwise, in English, Hindi and Hinglish.
# Saves data/raw/youtube_video_candidates.csv. Channel names are not saved.
# Quota: each search costs 100 units; video details cost 1 unit per 50 videos.
import sys
import pandas as pd
import youtube_api as yt

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = yt.ROOT

QUERIES = [  # (query, relevanceLanguage, topic)
    ("splitting expenses with friends india", "en", "splitting"),
    ("how to split bills with friends without fighting", "en", "splitting"),
    ("flatmates sharing expenses india", "en", "flatmates"),
    ("roommate problems money india", "en", "flatmates"),
    ("flatmates kharcha hisab kaise kare", "hi", "flatmates"),
    ("रूममेट के साथ खर्च कैसे बांटें", "hi", "flatmates"),
    ("trip with friends expenses split", "en", "trips"),
    ("friends trip budget hisab kitab", "hi", "trips"),
    ("lending money to friends india", "en", "lending"),
    ("friend not returning money what to do", "en", "lending"),
    ("dost paise wapas nahi kar raha", "hi", "lending"),
    ("udhaar diye paise wapas kaise le", "hi", "lending"),
    ("दोस्त उधार पैसे वापस नहीं कर रहा", "hi", "lending"),
    ("splitwise app review india", "en", "splitwise"),
    ("how to use splitwise app", "en", "splitwise"),
    ("splitwise app hindi", "hi", "splitwise"),
    ("splitwise premium daily limit", "en", "splitwise"),
    ("who pays the bill friends group dinner india", "en", "splitting"),
]

rows = []
for q, lang, topic in QUERIES:
    try:
        r = yt.call("search", cost=100, part="snippet", q=q, type="video", regionCode="IN",
                    relevanceLanguage=lang, maxResults=25)
    except yt.ApiError as e:
        print("search failed:", q, e); continue
    for it in r.get("items", []):
        rows.append({"video_id": it["id"]["videoId"], "query": q, "topic": topic,
                     "title": it["snippet"]["title"], "published": it["snippet"]["publishedAt"][:10]})
    print(f"{q}: {len(r.get('items', []))}")

v = pd.DataFrame(rows)
v = v.groupby("video_id", as_index=False).agg(title=("title", "first"), published=("published", "first"),
                                              topic=("topic", lambda x: ";".join(sorted(set(x)))),
                                              queries=("query", lambda x: " | ".join(sorted(set(x)))))
# details: comment count, language, whether comments are on
stats = {}
ids = list(v["video_id"])
for i in range(0, len(ids), 50):
    r = yt.call("videos", cost=1, part="statistics,snippet", id=",".join(ids[i:i + 50]))
    for it in r.get("items", []):
        s, sn = it.get("statistics", {}), it["snippet"]
        stats[it["id"]] = {"comment_count": int(s["commentCount"]) if "commentCount" in s else None,
                           "view_count": int(s.get("viewCount", 0)),
                           "language": sn.get("defaultAudioLanguage") or sn.get("defaultLanguage") or "not stated",
                           "description_start": (sn.get("description") or "")[:200].replace("\n", " ")}
v = v.join(pd.DataFrame.from_dict(stats, orient="index"), on="video_id")
v = v.sort_values(["topic", "comment_count"], ascending=[True, False])
v.to_csv(ROOT / "data/raw/youtube_video_candidates.csv", index=False, encoding="utf-8-sig")
print("Unique videos:", len(v), "| quota units used this run:", yt.UNITS_USED)
