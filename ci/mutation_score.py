"""Count every mutant. Reject incomplete sessions and broken test runs."""

import json
import sys
from collections import Counter
from pathlib import Path


def score(path):
    results = [json.loads(row)[1] for row in path.read_text(encoding="utf-8-sig").splitlines()]
    if not results or any(not r or r["worker_outcome"] != "normal" for r in results):
        raise SystemExit("Empty or incomplete mutation session")
    counts = Counter(r["test_outcome"] for r in results)
    if set(counts) - {"killed", "survived"}:
        raise SystemExit(f"Unexpected test outcome: {counts}")
    if any(("passed" if r["test_outcome"] == "survived" else "failed") not in r["output"]
           for r in results):
        raise SystemExit("Check runner errors or timeouts in the mutation log")
    killed, total = counts["killed"], len(results)
    print(f"Killed {killed}/{total}; survived {counts['survived']}")
    print(f"Mutation Score = {100 * killed / total:.2f}% (required > 70%)")
    if 100 * killed <= 70 * total:
        raise SystemExit("Mutation Score did not exceed 70%")


if __name__ == "__main__":
    score(Path(sys.argv[1]))
