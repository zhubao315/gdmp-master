#!/usr/bin/env python3
"""机械探测已知 GDMP 端点（只读，不含凭据）。默认校验 TLS；HTTP 200 只证明可达。"""
import datetime
import json
import os
import ssl
import urllib.request

DEFAULTS = {
    "docs_9191": "https://127.0.0.1:9191/",
    "product_app": "http://127.0.0.1:8080/",
    "product_external": "http://127.0.0.1:3280/",
}


def http(url):
    if not url:
        return "not-configured"
    ctx = ssl.create_default_context()
    if os.environ.get("GDMP_INSECURE_TLS") == "1":
        ctx = ssl._create_unverified_context()
    try:
        with urllib.request.urlopen(url, timeout=8, context=ctx) as resp:
            return str(resp.status)
    except Exception:
        return "unavailable"


def main():
    endpoints = {}
    for key, default in DEFAULTS.items():
        endpoints[key] = http(os.environ.get("GDMP_" + key.upper(), default))
    print(json.dumps({
        "collected_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "endpoints": endpoints,
        "note": "HTTP 200 only proves reachability, not platform health; set GDMP_*_URL for real targets",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
