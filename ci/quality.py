"""Run against the job's disposable, loopback-only SonarQube container."""

import base64
import json
import secrets
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from gate import setup
from history import collect, git
from scanner import KEY
from trend import plot

URL = "http://127.0.0.1:19016"
OUTPUT = Path("artifacts")


def client(password):
    authorization = base64.b64encode(f"admin:{password}".encode()).decode()

    def api(path, post=False, **params):
        query = urlencode(params)
        request = Request(f"{URL}/api/{path}" + ("" if post else "?" + query),
                          data=query.encode() if post else None,
                          headers={"Authorization": "Basic " + authorization})
        with urlopen(request, timeout=30) as response:
            return json.loads(response.read() or "{}")

    return api


def main():
    initial = client("admin")
    for _ in range(120):
        try:
            if initial("system/status")["status"] == "UP":
                break
        except (URLError, ConnectionError):
            pass
        time.sleep(2)
    else:
        raise TimeoutError("SonarQube did not start")
    password = secrets.token_urlsafe(27) + "a3M!"
    initial("users/change_password", True, login="admin", previousPassword="admin",
            password=password)
    api = client(password)
    setup(api, KEY)
    token = api("user_tokens/generate", True, name="job")["token"]
    try:
        # A PR build uses the merge commit and its first parent, the base branch.
        revisions = git("rev-list", "--first-parent", "--max-count=10", "HEAD")
        gate = collect(api, URL, token, revisions.decode().splitlines()[::-1], OUTPUT)
    finally:
        api("user_tokens/revoke", True, name="job")
    plot(OUTPUT / "metrics_history.csv")
    print("SonarQube Quality Gate:", gate["status"])
    for condition in gate["conditions"]:
        print(condition["metricKey"], condition.get("actualValue"), condition["status"])
    if gate["status"] != "OK":
        raise SystemExit("SonarQube Quality Gate failed")


if __name__ == "__main__":
    main()
