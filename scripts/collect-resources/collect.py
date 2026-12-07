#!/usr/bin/env python3
"""机械采集本机资源基线（只读）。注意：本机可能不运行 GDMP。参数列表形式，不使用 shell=True。"""
import datetime
import json
import subprocess


def run(argv):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=30, check=True).stdout.strip()
    except Exception:
        return "unavailable"


def main():
    print(json.dumps({
        "collected_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "kernel": run(["uname", "-sr"]),
        "cpu_cores": run(["nproc"]),
        "memory": run(["free", "-h"]),
        "disk": run(["df", "-h", "/", "/data"]),
        "note": "OpenCode host may not host GDMP; do NOT use as GDMP baseline",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
