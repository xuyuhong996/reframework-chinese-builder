"""复用云端检查链，在下载计数过期时通知原统计工作流补采样。"""

from datetime import datetime, timedelta

from scripts.github_actions import ACTIVE_STATUSES
from scripts.update_download_stats import readHistory

DOWNLOAD_WORKFLOW = "download-stats.yml"
REFRESH_INTERVAL = timedelta(hours=1)


def samplingDue(history, now):
    """按真实采样时间判断过期，避免把旧日期当成实时计数。"""
    if now.tzinfo is None:
        raise ValueError("检查时间必须包含时区。")
    if not history["history"] or not history.get("updatedAt"):
        return True
    sampledAt = datetime.fromisoformat(history["updatedAt"])
    if sampledAt.tzinfo is None or sampledAt > now:
        raise ValueError("下载统计的采样时间无效，保留原有历史。")
    return now - sampledAt >= REFRESH_INTERVAL


def checkDownloadStats(client, historyPath, now):
    """只派发过期且没有排队任务的统计，不修改计数或扩大写权限。"""
    history = readHistory(historyPath, client.repository)
    if not samplingDue(history, now):
        return f"下载计数最近一小时内已更新：`{history['updatedAt']}`，无需补采样。"
    workflow = client.request(f"/actions/workflows/{DOWNLOAD_WORKFLOW}")
    if workflow["state"] != "active":
        return "下载统计工作流已停用，未自动恢复或派发。"
    active = next((run for run in client.runs(DOWNLOAD_WORKFLOW) if run["status"] in ACTIVE_STATUSES), None)
    if active:
        return f"已有下载统计任务，未重复触发：{active['html_url']}"
    result = client.dispatch(DOWNLOAD_WORKFLOW, {})
    return f"下载计数超过一小时未更新或尚未采样，已通知原统计工作流：{result['html_url']}"
