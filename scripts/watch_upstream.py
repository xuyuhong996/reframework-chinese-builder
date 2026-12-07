"""在 GitHub 内检查上游，并通过等待计时器继续下一轮。"""

import argparse
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from scripts.build_support import writeMessage
from scripts.download_stats_schedule import checkDownloadStats
from scripts.github_actions import ACTIVE_STATUSES, GitHubClient
from scripts.notify_nexus import SOURCE_REPOSITORY
from scripts.update_download_stats import HISTORY_PATH
from scripts.upstream_release import UpstreamRelease

UPSTREAM = "praydog/REFramework-nightly"
BUILD_WORKFLOW = "build-release.yml"
WATCH_WORKFLOW = "watch-upstream.yml"
ENVIRONMENT = "upstream-check"
PROBE_ENVIRONMENT = "upstream-check-probe"
INTERVAL_MINUTES = 30
PROBE_INTERVAL_MINUTES = 1
HASH_PREFIX_LENGTH = 12


def report(message):
    writeMessage(message)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with Path(summary).open("a", encoding="utf-8") as output:
            output.write(message + "\n\n")


def validateEnvironment(client, probe=False):
    name = PROBE_ENVIRONMENT if probe else ENVIRONMENT
    expected = PROBE_INTERVAL_MINUTES if probe else INTERVAL_MINUTES
    environment = client.request(f"/environments/{name}")
    timers = [rule["wait_timer"] for rule in environment["protection_rules"] if rule["type"] == "wait_timer"]
    if timers != [expected]:
        raise ValueError(f"{name} 必须配置 {expected} 分钟等待，已停止，避免连续空转。")


def publishedSource(release):
    if release.get("draft") or release.get("prerelease"):
        raise ValueError("最新汉化发布不是正式成品。")
    body = (release.get("body") or "").replace("\r\n", "\n")
    tags = re.findall(r"^Nightly 发布: (nightly-[0-9]{5}-[0-9a-f]{40})$", body, re.MULTILINE)
    if len(tags) != 1:
        raise ValueError("最新汉化发布缺少唯一的官方版本标识。")
    source = UpstreamRelease.fromTag(tags[0])
    packages = [
        asset
        for asset in release.get("assets", [])
        if asset.get("name") == f"REFramework-Nightly-{source.number}.zip"
    ]
    if len(packages) != 1 or packages[0].get("state") != "uploaded":
        raise ValueError("最新汉化 ZIP 尚未完整发布。")
    digest = packages[0].get("digest") or ""
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        raise ValueError("最新汉化 ZIP 缺少有效摘要。")
    if release.get("tag_name") != "build-" + digest[7:][:HASH_PREFIX_LENGTH]:
        raise ValueError("最新汉化 ZIP 摘要与发布标签不一致。")
    return source


def checkUpstream(client, probe=False):
    validateEnvironment(client, probe)
    upstream = UpstreamRelease.fromTag(client.request("/releases/latest", repository=UPSTREAM)["tag_name"])
    published = publishedSource(client.request("/releases/latest"))
    report(f"官方版本：`{upstream.tag}`；汉化版本：`{published.tag}`。")
    if upstream.tag == published.tag or int(published.number) > int(upstream.number):
        report("汉化已同步或版本更高，无需构建。")
        return
    active = next((run for run in client.runs(BUILD_WORKFLOW) if run["status"] in ACTIVE_STATUSES), None)
    if active:
        report(f"已有构建任务，未重复触发：{active['html_url']}")
        return
    result = client.dispatch(
        BUILD_WORKFLOW, {"check_only": "false", "publish_release": "true", "skip_if_current": "true"}
    )
    report(f"已通知现有构建发布流程：{result['html_url']}")


def scheduleNext(client, runId):
    workflow = client.request(f"/actions/workflows/{WATCH_WORKFLOW}")
    if workflow["state"] != "active":
        report("云端检查工作流已停用，不再创建下一轮。")
        return
    # 下一轮始终回到正式计时器；测试输入不会沿着链条继续传播。
    validateEnvironment(client)
    current = client.request(f"/actions/runs/{runId}")
    successors = [
        run
        for run in client.runs(WATCH_WORKFLOW)
        if run["id"] != runId
        and run["created_at"] >= current["created_at"]
        and run["status"] in ACTIVE_STATUSES
    ]
    if successors:
        report(f"已有下一轮检查，未重复创建：{successors[0]['html_url']}")
        return
    result = client.dispatch(WATCH_WORKFLOW, {"probe": "false"})
    report(f"下一轮已创建，将由 GitHub 等待 {INTERVAL_MINUTES} 分钟后执行：{result['html_url']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "downloads", "next"))
    arguments = parser.parse_args()
    try:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if (
            os.environ.get("GITHUB_ACTIONS") != "true"
            or os.environ.get("GITHUB_REPOSITORY") != SOURCE_REPOSITORY
            or os.environ.get("GITHUB_REF") != "refs/heads/main"
            or not token
        ):
            raise ValueError("此检查仅允许在指定 GitHub 仓库的 main 分支内运行。")
        client = GitHubClient(SOURCE_REPOSITORY, token)
        if arguments.action == "check":
            checkUpstream(client, os.environ.get("PROBE") == "true")
        elif arguments.action == "downloads":
            validateEnvironment(client, os.environ.get("PROBE") == "true")
            report(checkDownloadStats(client, HISTORY_PATH, datetime.now(timezone.utc)))
        else:
            scheduleNext(client, int(os.environ["GITHUB_RUN_ID"]))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        report(f"::error::云端检查未完成：{error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
