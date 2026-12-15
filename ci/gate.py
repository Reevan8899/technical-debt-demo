GATE = "Orders quality gate"
RULES = [
    ("new_coverage", "LT", 80),
    ("new_duplicated_lines_density", "GT", 3),
    ("new_violations", "GT", 0),
    ("software_quality_maintainability_rating", "GT", 1),
    ("coverage", "LT", 80),
    ("duplicated_lines_density", "GT", 3),
]


def setup(api, key):
    """Prepare a fresh disposable server and its project."""
    api("projects/create", True, name=key, project=key, mainBranch="main")
    api("qualitygates/create", True, name=GATE)
    existing = {c["metric"]: c for c in api("qualitygates/show", name=GATE)["conditions"]}
    for metric, op, threshold in RULES:
        if metric in existing:
            condition = existing[metric]
            if condition["op"] != op or int(condition["error"]) != threshold:
                raise RuntimeError(f"Unexpected default rule for {metric}")
            continue
        api("qualitygates/create_condition", True, gateName=GATE, metric=metric,
            op=op, error=threshold)
    api("qualitygates/select", True, gateName=GATE, projectKey=key)
    api("settings/set", True, component=key,
        key="sonar.qualitygate.ignoreSmallChanges", value="false")
    api("new_code_periods/set", True, project=key, type="PREVIOUS_VERSION")
