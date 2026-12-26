# Milestone 3: combine sources, clean, give IDs, apply the wide word filter, and count.
# Raw files are never changed. Older Splitwise reviews (before 2024-01-01) stay in data/raw
# but are left out of the clean data (the researcher's decision, 24 Dec 2026).
# Output: data/clean/clean_posts.csv, data/results/m3_counts.csv,
#         data/results/m3_filter_removed_sample.csv (100 random removed posts, seed 42, for Claude to read)
import re, sys
from pathlib import Path
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw"
START = "2024-01-01"
SEED = 42
FILTER_VERSION = sys.argv[1] if len(sys.argv) > 1 else "v1"

def hide_personal(text):
    text = re.sub(r"\S+@\S+", "[hidden]", text)                                   # emails and UPI IDs
    text = re.sub(r"(?<!\d)(?:\+?\d[\s-]?){9,}\d(?!\d)", "[number]", text)        # phone and long ID numbers
    text = re.sub(r"(?<![\w/])/?u/[A-Za-z0-9_-]{3,}", "[user]", text)              # Reddit usernames
    text = re.sub(r"(?<!\w)@[A-Za-z0-9_.]{2,}", "[user]", text)                    # @handles
    return text

# ---- wide word filter: marks posts that MAY be about shared expenses (not a label) ----
WIDE = {
 "v1": r"split|shar(?:e|ed|es|ing)\b|group|owe|owing|settl|pay\s?back|paid back|lend|lent|borrow|debt|loan"
       r"|friend|room\s?mate|flat\s?mate|house\s?mate|partner|wife|husband|family|colleague|trip|travel|vacation|holiday"
       r"|rent|bill|expense|balance|amount|money|cash|upi|gpay|phonepe|paytm|transfer|remind|pending"
       r"|hisab|hisaab|udhar|udhaar|paise|paisa|kharcha|baki|baaki"
       r"|पैसे|पैसा|उधार|हिसाब|खर्च|बाकी|பணம்|கடன்|செலவு",
}
# v2: after the check of 100 removed posts found 6 wrongly removed (data/results/m3_filter_check_v1_claude.csv)
WIDE["v2"] = WIDE["v1"] + (r"|transaction|payment|calculat|\bmaths?\b|car\s?pool|\bdost|\byaar|\bpese|\bpaiso"
                           r"|rupee|\brs\.?\s?\d|₹|dividir|gastos|partager")
WIDE_RE = re.compile(WIDE[FILTER_VERSION], re.I)

# ---- load sources ----
main = pd.read_csv(RAW / "three_app_reviews.csv", encoding="utf-8-sig")
topup = pd.read_csv(RAW / "splitwise_topup.csv", encoding="utf-8-sig")
play = pd.concat([main[main["app"] == "Splitwise"], topup]).drop_duplicates("id")
play = play.assign(source="Play Store", role="main")
other = pd.read_csv(RAW / "extra_evidence_other_apps.csv", encoding="utf-8-sig").assign(
    source="Play Store (other app)", role="extra evidence - other app")
ios = pd.read_csv(RAW / "app_store_reviews.csv", encoding="utf-8-sig").assign(source="App Store", role="main")
man = pd.read_csv(RAW / "manual_posts.csv", encoding="utf-8-sig", dtype=str).fillna("")
man = man.assign(app="not stated", id=["M" + str(i) for i in range(len(man))], star=pd.NA,
                 source="Manual: " + man["source"], role="main")
yt = pd.read_csv(RAW / "youtube_comments.csv", encoding="utf-8-sig")
yt = yt.assign(app="not stated", id=yt["comment_id"], star=pd.NA,
               link="https://www.youtube.com/watch?v=" + yt["video_id"],
               source="YouTube (" + yt["category"] + ")",
               role=yt["category"].map({"splitting": "main",
                                        "lending": "lending - feelings and behaviour only, never counted for how common"}))

cols = ["source", "role", "app", "id", "star", "date", "text", "link"]
allp = pd.concat([d.reindex(columns=cols) for d in (play, ios, other, man, yt)], ignore_index=True)
allp["text"] = allp["text"].fillna("").astype(str)
group = allp["source"].where(~allp["source"].str.startswith("Manual"), "Manual posts")
counts = pd.DataFrame({"collected": group.value_counts()})

def step(mask, name):
    global allp, group
    allp, group = allp[mask], group[mask]
    counts[name] = group.value_counts()

# 1. date: Splitwise store reviews from 2024-01-01 only (manual posts and other-app reviews kept)
store_sw = allp["source"].isin(["Play Store", "App Store"])
step(~store_sw | (allp["date"] >= START), "after_date_cut")
# 2. hide personal details (before duplicate check, so masked copies match)
allp = allp.assign(text=allp["text"].map(hide_personal).str.strip())
# 3. empty and under 5 words
step(allp["text"].str.split().str.len().fillna(0) >= 5, "5_words_or_more")
# 4. duplicates: same text after lower-casing and squeezing spaces, keep the first
norm = allp["text"].str.lower().str.replace(r"\s+", " ", regex=True)
step(~norm.duplicated(), "cleaned")

# 5. IDs, with a prefix per source so later manual posts do not change other IDs
prefix = {"Play Store": "PS", "App Store": "AS", "Play Store (other app)": "OA",
          "YouTube (splitting)": "YS", "YouTube (lending)": "YL"}
allp = allp.reset_index(drop=True)
allp["post_id"] = [prefix.get(s, "MP") for s in allp["source"]]
allp["post_id"] = allp["post_id"] + "-" + (allp.groupby("post_id").cumcount() + 1).astype(str).str.zfill(5)

# 6. wide filter
allp["kept_by_filter"] = allp["text"].str.contains(WIDE_RE)
allp["filter_version"] = FILTER_VERSION
counts["kept"] = group.reset_index(drop=True)[allp["kept_by_filter"]].value_counts()
counts = counts.fillna(0).astype(int)
counts.loc["Total"] = counts.sum()

out_cols = ["post_id", "source", "role", "app", "star", "date", "text", "link", "kept_by_filter", "filter_version", "id"]
allp[out_cols].to_csv(ROOT / "data/clean/clean_posts.csv", index=False, encoding="utf-8-sig")
counts.to_csv(ROOT / f"data/results/m3_counts_{FILTER_VERSION}.csv")
print(counts.to_string())

removed = allp[~allp["kept_by_filter"]]
smp = removed.sample(n=min(100, len(removed)), random_state=SEED)[["post_id", "source", "star", "text"]]
smp_file = ROOT / f"data/results/m3_filter_removed_sample_{FILTER_VERSION}.csv"
if not smp_file.exists():   # never overwrite a sample Claude has already read
    smp.to_csv(smp_file, index=False, encoding="utf-8-sig")
print("\nRemoved by filter:", len(removed), "| sample to read:", len(smp))
print("Play Store kept by star (2024+):")
print(allp[allp.source == "Play Store"].groupby("star")["kept_by_filter"].agg(["size", "sum"]).to_string())
