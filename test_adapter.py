"""Proof: Merge-shaped data -> adapter -> unchanged engine -> 100 ranked rows. Cross-encoder stubbed (no HF download)."""
import sys, types, random, csv
import numpy as np
sys.modules["sentence_transformers"] = types.SimpleNamespace(CrossEncoder=object)
import merge_adapter, rank

random.seed(1)
N = 5000
with open("mock.jsonl", "w") as f:
    import json
    for c in merge_adapter.mock(N):
        f.write(json.dumps(merge_adapter.to_engine(c)) + "\n")

class Stub:  # random CE score; real model plugs in via rank.load_model()
    def predict(self, pairs, **k): return np.random.rand(len(pairs))

rank.run("mock.jsonl", "jd.md", "mock_out.csv", None, model=Stub())
rows = list(csv.DictReader(open("mock_out.csv")))
assert len(rows) == 100 and rows[0]["rank"] == "1", rows[:1]
assert all(0 < float(r["score"]) <= 1 for r in rows), "nan/zero score"
print("OK", len(rows), "ranked from", N)