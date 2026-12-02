# -*- coding: utf-8 -*-
"""云端兜底预检：线上页面数据若仍在有效期内，就跳过本轮云端采集。

用法：
    python cloud_bootstrap.py            # 页面新鲜则退出码 78（跳过），否则 0
    python cloud_bootstrap.py --force    # 强制继续
"""
from __future__ import annotations

import re
import sys
from datetime import datetime, timedelta, timezone

import requests

SITE_URL = "https://jhyjhyjhy123456789-collab.github.io/worldpulse/"
STALE_HOURS = 5          # 线上数据超过这个时长，视为本机已离线，云端接管
BJ = timezone(timedelta(hours=8))
PATTERN = re.compile(r"生成于\s*(\d{4}-\d{2}-\d{2})\s(\d{2}:\d{2})")


def main(argv=None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if "--force" in argv:
        print("force 模式：直接执行云端采集")
        return 0

    try:
        r = requests.get(SITE_URL, timeout=20,
                         headers={"User-Agent": "WorldPulse-CloudCheck", "Cache-Control": "no-cache"})
        m = PATTERN.search(r.text)
    except Exception as exc:                     # 页面拿不到就认为需要兜底
        print("线上页面不可读（%s），执行云端兜底" % type(exc).__name__)
        return 0

    if not m:
        print("页面里未找到生成时间，执行云端兜底")
        return 0

    born = datetime.strptime("%s %s" % (m.group(1), m.group(2)), "%Y-%m-%d %H:%M").replace(tzinfo=BJ)
    age = datetime.now(BJ) - born
    print("线上数据生成于 %s，已过去 %.1f 小时（阈值 %d 小时）" % (born.strftime("%Y-%m-%d %H:%M"),
                                                          age.total_seconds() / 3600, STALE_HOURS))
    if age < timedelta(hours=STALE_HOURS):
        print("本机仍在正常更新，跳过云端兜底")
        return 78
    print("数据已过期，云端接管本轮")
    return 0


if __name__ == "__main__":
    sys.exit(main())
