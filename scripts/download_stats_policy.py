"""下载计数的检查频率与持久化规则。"""

from datetime import datetime, timedelta

REFRESH_MINUTES = 5
REFRESH_INTERVAL = timedelta(minutes=REFRESH_MINUTES)
HEARTBEAT_INTERVAL = timedelta(hours=1)


def samplingDue(history, now, interval=REFRESH_INTERVAL):
    """按实际时间判断是否过期，拒绝错误或来自未来的采样时间。"""
    if now.tzinfo is None:
        raise ValueError("检查时间必须包含时区。")
    if not history["history"] or not history.get("updatedAt"):
        return True
    sampledAt = datetime.fromisoformat(history["updatedAt"])
    if sampledAt.tzinfo is None or sampledAt > now:
        raise ValueError("下载统计的采样时间无效，保留原有历史。")
    return now - sampledAt >= interval


def shouldPersistSample(previous, updated):
    """数值变化或跨日立即落盘；没有变化时每小时保留一次时间记录。"""
    if previous["assets"] != updated["assets"] or previous["history"] != updated["history"]:
        return True
    return samplingDue(previous, datetime.fromisoformat(updated["updatedAt"]), HEARTBEAT_INTERVAL)
