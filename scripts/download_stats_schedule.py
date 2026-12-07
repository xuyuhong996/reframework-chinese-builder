"""继续五分钟下载计数检查链，并支持已有云端检查链补启动。"""

import argparse
import os
import sys

from scripts.download_stats_policy import REFRESH_MINUTES, samplingDue
from scripts.github_actions import ACTIVE_STATUSES, GitHubClient, report, validateWaitTimer
from scripts.notify_nexus import SOURCE_REPOSITORY
from scripts.update_download_stats import readHistory

DOWNLOAD_WORKFLOW = "download-stats.yml"
DOWNLOAD_ENVIRONMENT = "download-count"


def validateDownloadEnvironment(client):
    validateWaitTimer(client, DOWNLOAD_ENVIRONMENT, REFRESH_MINUTES)


def checkDownloadStats(client, historyPath, now):
    """只派发过期且没有排队任务的统计，不修改计数或扩大写权限。"""
    history = readHistory(historyPath, client.repository)
    if not samplingDue(history, now):
        return f"下载计数最近 {REFRESH_MINUTES} 分钟内已更新：`{history['updatedAt']}`，无需补采样。"
    workflow = client.request(f"/actions/workflows/{DOWNLOAD_WORKFLOW}")
    if workflow["state"] != "active":
        return "下载统计工作流已停用，未自动恢复或派发。"
    active = next((run for run in client.runs(DOWNLOAD_WORKFLOW) if run["status"] in ACTIVE_STATUSES), None)
    if active:
        return f"已有下载统计任务，未重复触发：{active['html_url']}"
    result = client.dispatch(DOWNLOAD_WORKFLOW, {})
    return f"下载计数超过 {REFRESH_MINUTES} 分钟未更新或尚未采样，已通知原统计工作流：{result['html_url']}"


def scheduleNextSample(client, runId):
    """等待由 GitHub 计时器承担，任务结束前只创建一个后继。"""
    workflow = client.request(f"/actions/workflows/{DOWNLOAD_WORKFLOW}")
    if workflow["state"] != "active":
        return "下载统计工作流已停用，不再创建下一轮。"
    validateDownloadEnvironment(client)
    current = client.request(f"/actions/runs/{runId}")
    successors = [
        run
        for run in client.runs(DOWNLOAD_WORKFLOW)
        if run["id"] != runId
        and run["created_at"] >= current["created_at"]
        and run["status"] in ACTIVE_STATUSES
    ]
    if successors:
        return f"已有下一轮下载计数检查，未重复创建：{successors[0]['html_url']}"
    result = client.dispatch(DOWNLOAD_WORKFLOW, {})
    return f"下一轮下载计数检查已创建，将等待 {REFRESH_MINUTES} 分钟：{result['html_url']}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("verify", "next"))
    arguments = parser.parse_args()
    try:
        token = os.environ.get("GITHUB_TOKEN", "").strip()
        if (
            os.environ.get("GITHUB_ACTIONS") != "true"
            or os.environ.get("GITHUB_REPOSITORY") != SOURCE_REPOSITORY
            or os.environ.get("GITHUB_REF") != "refs/heads/main"
            or not token
        ):
            raise ValueError("计数检查链仅允许在指定 GitHub 仓库的 main 分支内运行。")
        client = GitHubClient(SOURCE_REPOSITORY, token)
        if arguments.action == "verify":
            validateDownloadEnvironment(client)
        else:
            report(scheduleNextSample(client, int(os.environ["GITHUB_RUN_ID"])))
        return 0
    except (OSError, RuntimeError, ValueError, KeyError, TypeError) as error:
        report(f"::error::下载计数检查未完成：{error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
