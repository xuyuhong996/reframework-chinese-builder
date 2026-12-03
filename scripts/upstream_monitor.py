"""独立于 GitHub 定时派发的本机兜底检查，只通知已有构建和发布流程。"""

# 独立脚本入口先定位维护仓库，再复用已有的版本与仓库校验。
# ruff: noqa: E402
import argparse
import json
import logging
import os
import re
import subprocess
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_support import writeMessage
from scripts.repository_identity import currentRepository
from scripts.upstream_release import UpstreamRelease

BUILDER = "xuyuhong996/reframework-chinese-builder"
PUBLISHER = "xuyuhong996/reframework-nexus-publisher"
UPSTREAM = "praydog/REFramework-nightly"
WORKFLOWS = {BUILDER: "build-release.yml", PUBLISHER: "publish-nexus.yml"}
API_VERSION = "2026-03-10"
ACTIVE_STATUSES = frozenset({"queued", "in_progress", "waiting", "pending", "requested"})
RETRYABLE_CONCLUSIONS = frozenset({"failure", "cancelled", "timed_out", "action_required", "stale"})
REQUEST_TIMEOUT_SECONDS = 20
READ_ATTEMPTS = 3
RECENT_RUN_LIMIT = 30
DISPATCH_COOLDOWN = timedelta(minutes=20)
RUN_WARNING_AGE = timedelta(hours=2)
LOG_MAX_BYTES = 262144
HASH_PREFIX_LENGTH = 12


class ApiError(RuntimeError):
    def __init__(self, code):
        self.code = code
        super().__init__(f"GitHub 接口返回 HTTP {code}，请检查网络、权限或服务状态。")


class GitHubClient:
    def __init__(self, token, proxy=""):
        self.token = token
        handler = ProxyHandler({"http": proxy, "https": proxy}) if proxy else ProxyHandler()
        self.opener = build_opener(handler)

    def request(self, repository, path, payload=None):
        method = "GET" if payload is None else "POST"
        request = Request(
            f"https://api.github.com/repos/{repository}{path}",
            data=None if payload is None else json.dumps(payload).encode("utf-8"),
            method=method,
            headers={
                "Authorization": "Bearer " + self.token,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": API_VERSION,
                "Content-Type": "application/json",
                "User-Agent": "REFramework-Upstream-Monitor",
            },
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
                raise ApiError(code) from None
            except (URLError, OSError):
                if attempt + 1 == attempts:
                    raise RuntimeError("GitHub 网络请求未完成；写入请求不会自动重发。") from None

    def runs(self, repository):
        workflow = WORKFLOWS[repository]
        return self.request(repository, f"/actions/workflows/{workflow}/runs?per_page={RECENT_RUN_LIMIT}")[
            "workflow_runs"
        ]

    def dispatch(self, repository, inputs):
        workflow = WORKFLOWS[repository]
        result = self.request(
            repository, f"/actions/workflows/{workflow}/dispatches", {"ref": "main", "inputs": inputs}
        )
        runId = result.get("workflow_run_id")
        if type(runId) is not int or runId <= 0:
            raise ValueError("通知已提交但运行编号未确认，停止重复发送。")
        if result.get("html_url") != f"https://github.com/{repository}/actions/runs/{runId}":
            raise ValueError("通知返回的运行地址未确认，停止重复发送。")
        return result


def utcNow():
    return datetime.now(timezone.utc)


def parsedTime(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def releaseIdentity(release):
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("汉化最新发布不是正式成品，停止通知。")
    body = (release.get("body") or "").replace("\r\n", "\n")
    markers = re.findall(r"^Nightly 发布: (nightly-[0-9]{5}-[0-9a-f]{40})$", body, re.MULTILINE)
    if len(markers) != 1:
        raise ValueError("汉化发布缺少唯一的官方版本标识。")
    source = UpstreamRelease.fromTag(markers[0])
    packageName = f"REFramework-Nightly-{source.number}.zip"
    packages = [asset for asset in release.get("assets", []) if asset.get("name") == packageName]
    if len(packages) != 1 or packages[0].get("state") != "uploaded":
        raise ValueError("汉化 ZIP 尚未完整发布。")
    digest = packages[0].get("digest") or ""
    tag = release.get("tag_name", "")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest) or tag != "build-" + digest[7:][:HASH_PREFIX_LENGTH]:
        raise ValueError("汉化 ZIP 摘要与发布标签不一致。")
    return source, tag


class Monitor:
    def __init__(self, client, state, checkpoint, now=None):
        self.client = client
        self.state = state
        self.checkpoint = checkpoint
        self.now = now or utcNow()

    def result(self, status, detail, run=None):
        self.state.update(status=status, detail=detail, checkedAt=self.now.isoformat())
        if run:
            self.state["runUrl"] = run["html_url"]
        self.checkpoint()
        return self.state

    def activeRun(self, runs):
        active = [run for run in runs if run["status"] in ACTIVE_STATUSES]
        if not active:
            return None
        run = active[0]
        if self.now - parsedTime(run["created_at"]) > RUN_WARNING_AGE:
            raise RuntimeError(f"已有任务运行超过两小时，请核对；未取消或重放：{run['html_url']}")
        return run

    def priorAttempt(self, repository, key, runs):
        attempt = self.state.setdefault("attempts", {}).get(repository)
        if not attempt or attempt["key"] != key:
            return None
        if attempt["status"] in ("sending", "unknown"):
            raise RuntimeError("上次通知结果未知，已保留记录并停止重复发送，请核对 GitHub 运行记录。")
        if self.now - parsedTime(attempt["attemptedAt"]) < DISPATCH_COOLDOWN:
            return self.result("waiting", "通知已提交，等待 GitHub 运行记录或成品更新。")
        runId = attempt.get("runId")
        if not runId:
            return None
        run = next((item for item in runs if item["id"] == runId), None)
        run = run or self.client.request(repository, f"/actions/runs/{runId}")
        if run["status"] != "completed":
            return self.result("waiting", "上次通知的任务尚未结束，停止重复发送。", run)
        if run["conclusion"] not in RETRYABLE_CONCLUSIONS:
            raise RuntimeError("上次任务已结束但目标状态尚未确认，请检查；未重复通知。")
        return None

    def dispatch(self, repository, key, inputs, runs):
        prior = self.priorAttempt(repository, key, runs)
        if prior:
            return prior
        attempt = {"key": key, "attemptedAt": self.now.isoformat(), "status": "sending"}
        self.state.setdefault("attempts", {})[repository] = attempt
        self.checkpoint()
        try:
            result = self.client.dispatch(repository, inputs)
        except ApiError as error:
            attempt["status"] = "rejected" if error.code in (400, 401, 403, 404, 422, 429) else "unknown"
            self.checkpoint()
            raise
        except (OSError, RuntimeError, ValueError):
            attempt["status"] = "unknown"
            self.checkpoint()
            raise
        attempt.update(status="accepted", runId=result["workflow_run_id"], runUrl=result["html_url"])
        return self.result("requested", f"已通知 {repository}，目标 {key}。", result)

    def confirmedPublication(self, tag, runs):
        confirmation = self.state.get("confirmedPublication", {})
        if confirmation.get("tag") == tag and not any(run["id"] == confirmation["runId"] for run in runs):
            runs = [*runs, self.client.request(PUBLISHER, f"/actions/runs/{confirmation['runId']}")]
        for run in runs:
            if (
                run["status"] == "completed"
                and run["conclusion"] == "success"
                and run.get("display_title") == f"Nexus 同步 {tag}"
            ):
                self.state["confirmedPublication"] = {"tag": tag, "runId": run["id"]}
                return run
        return None

    def run(self):
        upstream = UpstreamRelease.fromTag(self.client.request(UPSTREAM, "/releases/latest")["tag_name"])
        release = self.client.request(BUILDER, "/releases/latest")
        builds = self.client.runs(BUILDER)
        self.state["upstreamTag"] = upstream.tag
        active = self.activeRun(builds)
        if active:
            return self.result("building", "已有构建或通知任务正在运行，不重复触发。", active)
        published, tag = releaseIdentity(release)
        self.state["publishedTag"] = tag
        if published.tag != upstream.tag and int(published.number) <= int(upstream.number):
            inputs = {"check_only": "false", "publish_release": "true", "skip_if_current": "true"}
            return self.dispatch(BUILDER, upstream.tag, inputs, builds)
        publishes = self.client.runs(PUBLISHER)
        active = self.activeRun(publishes)
        if active:
            return self.result("publishing", "N网已有同步任务正在运行，不重复通知。", active)
        completed = self.confirmedPublication(tag, publishes)
        if completed:
            return self.result("synchronized", "官方版本、汉化成品及对应 N网同步任务均已核对。", completed)
        return self.dispatch(PUBLISHER, tag, {"source_tag": tag, "check_only": "false"}, publishes)


def credential(repository):
    if currentRepository(repository) != BUILDER:
        raise ValueError("兜底检查只能从指定的汉化构建仓库运行。")
    result = subprocess.run(
        ["git", "credential", "fill"],
        cwd=repository,
        input="protocol=https\nhost=github.com\n\n",
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "Never"},
    )
    values = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    if result.returncode or not values.get("password"):
        raise RuntimeError("GitHub 本机登录不可用；请先确认 Git 登录，未弹窗或写入凭据文件。")
    return values["password"]


@contextmanager
def singleInstance(directory):
    with (directory / "monitor.lock").open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(lock, fcntl.LOCK_UN)


def checkOnce(settings):
    directory = settings.state_dir.resolve()
    directory.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(
        directory / "monitor.log", maxBytes=LOG_MAX_BYTES, backupCount=1, encoding="utf-8"
    )
    logging.basicConfig(
        level=logging.INFO, handlers=[handler], format="%(asctime)s %(levelname)s %(message)s"
    )
    statePath = directory / "status.json"
    with singleInstance(directory):
        try:
            state = json.loads(statePath.read_text("utf-8")) if statePath.exists() else {}
        except (OSError, ValueError):
            logging.error("检查状态无法读取，已保留原文件并停止发送，请核对 status.json。")
            raise

        def checkpoint():
            temporary = statePath.with_suffix(".tmp")
            temporary.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(statePath)

        try:
            client = GitHubClient(credential(settings.repository_dir), settings.proxy)
            result = Monitor(client, state, checkpoint).run()
            logging.info("%s %s", result["status"], result["detail"])
            return result
        except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
            state.update(status="error", checkedAt=utcNow().isoformat(), detail=str(error))
            checkpoint()
            logging.error("%s", error)
            raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository-dir", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument(
        "--state-dir",
        type=Path,
        default=Path(os.environ.get("LOCALAPPDATA", Path.home())) / "REFrameworkSync",
    )
    parser.add_argument("--proxy", default="")
    settings = parser.parse_args()
    try:
        result = checkOnce(settings)
        if sys.stdout is not None:
            writeMessage(json.dumps(result, ensure_ascii=False))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        if sys.stderr is not None:
            writeMessage(f"兜底检查未完成：{error}", stream=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
