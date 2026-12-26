"""Milestone 8: counts behind the nine answers (label_v2 locked, relevant posts only).
Groups B and C are targeted: they show how people describe things, not how common.
Writes data/results/m8_profile.csv and m8_phrases.csv."""
import json
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results"
lab = pd.DataFrame([json.loads(l) for l in (ROOT / "data/labels/locked/all_labels_v2_locked.jsonl").read_text(encoding="utf-8").splitlines()])
rel = lab[lab.relevant == "yes"].copy()
rel["grp"] = rel.sample_group.str[0]
rows = []
for f in ["voice", "group_type", "role", "stuck_step", "how_settled", "speed", "blocks_settling", "confidence"]:
    for v, n in rel[f].value_counts().items():
        rows.append((f, v, int(n), int((rel[rel[f] == v].grp == "A").sum()), int((rel[rel[f] == v].grp == "B").sum()), int((rel[rel[f] == v].grp == "C").sum())))
for f in ["checked_or_doubted", "workaround", "unmet_need"]:
    s = rel[rel[f] != "not stated"]
    rows.append((f, "stated", len(s), int((s.grp == "A").sum()), int((s.grp == "B").sum()), int((s.grp == "C").sum())))
quick = rel.main_reason.isin(["8 Pay your own share now", "9 Taking turns, evening out", "13 App does the math, so it settles"])
rows.append(("bias2", "quick-settling reason posts", int(quick.sum()), int((rel[quick].grp == "A").sum()), int((rel[quick].grp == "B").sum()), int((rel[quick].grp == "C").sum())))
rows.append(("bias2", "problem reason posts", int((~quick & ~rel.main_reason.isin(["not stated", "14 Other"])).sum()), 0, 0, 0))
p = pd.DataFrame(rows, columns=["field", "value", "all_relevant", "A", "B", "C"])
p.to_csv(RES / "m8_profile.csv", index=False)
ph = rel.melt(id_vars=["id", "grp", "main_reason"], value_vars=["checked_or_doubted", "workaround", "unmet_need"], var_name="field", value_name="phrase")
ph = ph[ph.phrase != "not stated"].sort_values(["field", "main_reason"])
ph.to_csv(RES / "m8_phrases.csv", index=False)
print(p.to_string(index=False))
print(ph.to_string(index=False))
