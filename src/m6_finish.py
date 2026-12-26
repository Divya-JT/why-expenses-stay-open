"""Milestone 6: combine all batch labels, count, and make a locked copy.

Writes:
  data/labels/all_labels_v1.jsonl            every label, with its sample group
  data/labels/locked/all_labels_v1_locked.jsonl  read-only copy, never changed
  data/labels/locked/all_labels_v1_locked.sha256
  data/labels/rejected.csv                   (header only if nothing was rejected)
  data/results/m6_counts.csv
"""
import hashlib
import json
import os
import stat
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "data" / "labels"
RES = ROOT / "data" / "results"

rows = []
for f in sorted(LAB.glob("batch_*.jsonl")) + sorted(LAB.glob("reserve_*.jsonl")):
    posts = pd.read_csv(f.with_name(f.stem + "_posts.csv"), dtype=str).set_index("post_id")
    for line in f.read_text(encoding="utf-8").splitlines():
        if line.strip():
            lab = json.loads(line)
            lab["sample_group"] = posts.loc[lab["id"], "group"]
            lab["star"] = posts.loc[lab["id"], "star"]
            lab["golden"] = posts.loc[lab["id"], "golden"]
            lab["batch"] = f.stem
            rows.append(lab)
df = pd.DataFrame(rows)
assert df.id.is_unique

rej = LAB / "rejected.csv"
if not rej.exists():
    pd.DataFrame(columns=["batch", "post_id", "reason"]).to_csv(rej, index=False)
rejected = pd.read_csv(rej)

out = LAB / "all_labels_v1.jsonl"
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

lock_dir = LAB / "locked"
lock_dir.mkdir(exist_ok=True)
lock = lock_dir / "all_labels_v1_locked.jsonl"
if lock.exists():
    raise SystemExit("locked copy already exists; not replacing it")
lock.write_bytes(out.read_bytes())
os.chmod(lock, stat.S_IREAD)
digest = hashlib.sha256(lock.read_bytes()).hexdigest()
(lock_dir / "all_labels_v1_locked.sha256").write_text(f"{digest}  {lock.name}\n")

fails = pd.read_csv(RES / "m6_check_failures.csv") if (RES / "m6_check_failures.csv").exists() else pd.DataFrame()
rel = df[df.relevant == "yes"]
grpA = df[df.sample_group.isin(["A: Play random", "A reserve"])]
counts = [
    ("labels saved", len(df)),
    ("labels rejected", len(rejected)),
    ("check failures, attempt 1", int((fails.attempt == 1).sum()) if len(fails) else 0),
    ("check failures, attempt 2", int((fails.attempt == 2).sum()) if len(fails) else 0),
    ("relevant yes", len(rel)),
    ("relevant no", int((df.relevant == "no").sum())),
    ("group A posts not relevant (replaced)", int(((df.sample_group == "A: Play random") & (df.relevant == "no")).sum())),
    ("reserve posts read", int((df.sample_group == "A reserve").sum())),
    ("reserve posts not relevant", int(((df.sample_group == "A reserve") & (df.relevant == "no")).sum())),
    ("group A relevant total", int((grpA.relevant == "yes").sum())),
    ("group B relevant", int(((df.sample_group == "B: settling store") & (df.relevant == "yes")).sum())),
    ("group C relevant", int(((df.sample_group == "C: YouTube") & (df.relevant == "yes")).sum())),
    ("golden posts labelled", int((df.golden == "yes").sum())),
    ("main_reason Other (14), relevant posts", int((rel.main_reason == "14 Other").sum())),
]
for s in ["1.0", "2.0", "3.0", "4.0", "5.0"]:
    counts.append((f"group A relevant, {s[0]} star", int(((grpA.star == s) & (grpA.relevant == "yes")).sum())))
c = pd.DataFrame(counts, columns=["measure", "count"])
other_pct = round(100 * (rel.main_reason == "14 Other").sum() / len(rel), 1)
c.loc[len(c)] = ["main_reason Other, % of relevant", other_pct]
c.to_csv(RES / "m6_counts.csv", index=False)
print(c.to_string(index=False))
print("\nmain_reason by group (relevant only):")
print(pd.crosstab(rel.main_reason, rel.sample_group.str[:1]).to_string())
print("sha256", digest[:16], "...")
