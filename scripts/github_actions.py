"""云端检查使用的 GitHub 接口，只读可重试，派发请求只发送一次。"""

import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from scripts.build_support import writeMessage
from scripts.notify_nexus import requestHeaders

REQUEST_TIMEOUT_SECONDS = 20
READ_ATTEMPTS = 3
ACTIVE_STATUSES = frozenset({"queued", "in_progress", "waiting", "pending", "requested"})


def report(message):
    writeMessage(message)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as output:
            output.write(message + "\n\n")


def validateWaitTimer(client, name, expectedMinutes):
    environment = client.request(f"/environments/{name}")
    timers = [rule["wait_timer"] for rule in environment["protection_rules"] if rule["type"] == "wait_timer"]
    if timers != [expectedMinutes]:
        raise ValueError(f"{name} 必须配置 {expectedMinutes} 分钟等待，已停止，避免连续空转。")


class NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class GitHubClient:
    def __init__(self, repository, token, opener=None):
        self.repository = repository
        self.token = token
        self.opener = opener or build_opener(NoRedirectHandler())

    def request(self, path, payload=None, repository=None):
        repository = repository or self.repository
        method = "GET" if payload is None else "POST"
        request = Request(
            f"https://api.github.com/repos/{repository}{path}",
            data=None if payload is None else json.dumps(payload).encode("utf-8"),
            method=method,
            headers={**requestHeaders(self.token), "Content-Type": "application/json"},
        )
        attempts = READ_ATTEMPTS if method == "GET" else 1
        for attempt in range(attempts):
            try:
                with self.opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
                    content = response.read()
                    return json.loads(content) if content else {}
            except HTTPError as error:
                code = error.code
                error.close()
                if method == "GET" and code >= 500 and attempt + 1 < attempts:
                    continue
                raise RuntimeError(f"GitHub 接口返回 HTTP {code}，未重发派发请求。") from None
            except (URLError, OSError):
                if attempt + 1 == attempts:
                    raise RuntimeError("GitHub 请求结果未确认，未自动重发派发请求。") from None

    def runs(self, workflow):
        return self.request(f"/actions/workflows/{workflow}/runs?per_page=30")["workflow_runs"]

    def dispatch(self, workflow, inputs):
        result = self.request(f"/actions/workflows/{workflow}/dispatches", {"ref": "main", "inputs": inputs})
        runId = result.get("workflow_run_id")
        if type(runId) is not int or runId <= 0:
            raise ValueError("派发响应缺少运行编号，结果未确认，未重发。")
        if result.get("html_url") != f"https://github.com/{self.repository}/actions/runs/{runId}":
            raise ValueError("派发返回地址不匹配，结果未确认，未重发。")
        return result
