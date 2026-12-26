# Extra evidence - Google Pay: apply word filters to the new Google Pay reviews; sample up to 100 for Claude to read.
import re, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
src = open(ROOT / "src/m3_clean.py", encoding="utf-8").read()
ns = {}
exec(src[src.index("WIDE = {"):src.index("WIDE_RE")], ns)        # reuse the exact wide filter text
WIDE2 = re.compile(ns["WIDE"]["v2"], re.I)
# Splitting part of the wide filter only (payment words like money/upi/transaction match almost every payment-app review)
SPLIT_PART = re.compile(r"split|shar(?:e|ed|es|ing)\b|group|owe|owing|settl|pay\s?back|paid back|lend|lent|borrow"
                        r"|friend|room\s?mate|flat\s?mate|house\s?mate|colleague|trip|hisab|hisaab|udhar|udhaar|kharcha|dost", re.I)
g = pd.read_csv(ROOT / "data/raw/gpay_reviews_extra.csv", encoding="utf-8-sig")
g["text"] = g["text"].fillna("")
g = g[g["text"].str.split().str.len() >= 5].drop_duplicates("text")
g["wide_v2"] = g["text"].str.contains(WIDE2)
g["split_part"] = g["text"].str.contains(SPLIT_PART)
print("collected:", len(pd.read_csv(ROOT / "data/raw/gpay_reviews_extra.csv", encoding="utf-8-sig")),
      "| 5+ words, no duplicates:", len(g), "| wide v2 matches:", int(g.wide_v2.sum()), "| splitting part matches:", int(g.split_part.sum()))
print(g.groupby("star")[["wide_v2", "split_part"]].sum().to_string())
smp = g[g.split_part].sample(n=min(100, int(g.split_part.sum())), random_state=42)
smp[["id", "star", "date", "text"]].to_csv(ROOT / "data/results/gpay_reviews_sample100.csv", index=False, encoding="utf-8-sig")
