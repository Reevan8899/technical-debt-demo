import json
import os
import shutil
import subprocess
import time
from pathlib import Path

KEY = "technical-debt-demo"
MEASURES = ("sqale_index,coverage,duplicated_lines_density,sqale_debt_ratio,"
            "software_quality_maintainability_rating,violations,lines_to_cover,"
            "ncloc,duplicated_lines,new_lines,new_coverage,new_violations")


def scan(api, url, token, folder, rev, output, key=KEY):
    """Scan once and read the gate for this exact SonarQube analysis."""
    args = [shutil.which("sonar-scanner"), f"-Dsonar.projectKey={key}",
            "-Dsonar.sources=app", "-Dsonar.python.version=3.12",
            "-Dsonar.sourceEncoding=UTF-8", "-Dsonar.scm.disabled=true",
            f"-Dsonar.projectVersion={rev[:10]}", f"-Dsonar.scm.revision={rev}",
            "-Dsonar.scanner.skipJreProvisioning=true",
            "-Dsonar.qualitygate.ignoreSmallChanges=false"]
    if (folder / "tests").exists():
        args.append("-Dsonar.tests=tests")
    if (folder / "coverage.xml").exists():
        args.append("-Dsonar.python.coverage.reportPaths=coverage.xml")
    env = dict(os.environ, SONAR_HOST_URL=url, SONAR_TOKEN=token)
    subprocess.run(args, cwd=folder, env=env, check=True)
    metadata = folder / ".scannerwork/report-task.txt"
    task_id = dict(row.split("=", 1) for row in metadata.read_text().splitlines())["ceTaskId"]
    for _ in range(120):
        task = api("ce/task", id=task_id)["task"]
        if task["status"] == "SUCCESS":
            break
        if task["status"] not in ("PENDING", "IN_PROGRESS"):
            raise RuntimeError(task.get("errorMessage", task["status"]))
        time.sleep(1)
    else:
        raise TimeoutError(task_id)
    status = api("qualitygates/project_status", analysisId=task["analysisId"])["projectStatus"]
    data = api("measures/component", component=key, metricKeys=MEASURES)
    values = {m["metric"]: m.get("value", m.get("period", {}).get("value"))
              for m in data["component"]["measures"]}
    issues = api("issues/search", componentKeys=key, resolved="false", ps=500)
    output.mkdir(exist_ok=True, parents=True)
    for name, result in [("measures", values), ("gate", status), ("issues", issues)]:
        (output / (name + ".json")).write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(rev[:10], values, "Quality Gate:", status["status"], flush=True)
    return status, values
