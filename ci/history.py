"""Reproduce the measurements from the ten most recent project snapshots."""

import csv
import io
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from scanner import scan


def git(*args):
    return subprocess.check_output(["git", *args])


def collect(api, url, token, revisions, output):
    """Use one server, one version per commit, and one isolated export per version."""
    history = output / "metrics_history.csv"
    output.mkdir(exist_ok=True, parents=True)
    with history.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["commit", "debt_minutes", "coverage", "duplication", "gate"])
        for rev in revisions:
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                with zipfile.ZipFile(io.BytesIO(git("archive", "--format=zip", rev))) as archive:
                    archive.extractall(root)
                if (root / "tests").is_dir():
                    subprocess.run([sys.executable, "-m", "pytest", "-q", "--cov=app",
                                    "--cov-branch", "--cov-report=xml", "tests"], cwd=root,
                                   check=True)
                gate, metrics = scan(api, url, token, root, rev, output / rev[:10])
                writer.writerow([rev, metrics["sqale_index"], metrics["coverage"],
                                 metrics["duplicated_lines_density"], gate["status"]])
                stream.flush()
    return gate
