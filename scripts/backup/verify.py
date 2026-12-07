#!/usr/bin/env python3
"""备份介质完整性校验（只读）。

用法：python3 scripts/backup/verify.py <manifest.json> [backup_root]
manifest 格式：{"backup_id": "...", "files": [{"path": "rel", "sha256": "..."}]}

只校验备份文件 SHA256 与清单一致。**不验证恢复成功**；restore_status 恒为 NOT_TESTED，
需 `runbooks/backup-restore-drill.md` 恢复演练 + 恢复验证。
"""
import hashlib
import json
import os
import sys

NOTE = "backup success does not imply restore success"


def sha256(fp):
    digest = hashlib.sha256()
    with open(fp, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    if len(sys.argv) < 2:
        print(json.dumps({"backup_status": "BLOCKED", "restore_status": "NOT_TESTED",
                          "note": NOTE, "reason": "manifest required"}, ensure_ascii=False, indent=2))
        return 0
    manifest_path = os.path.abspath(sys.argv[1])
    if not os.path.exists(manifest_path):
        print(json.dumps({"backup_status": "BLOCKED", "restore_status": "NOT_TESTED",
                          "note": NOTE, "reason": "manifest not found"}, ensure_ascii=False, indent=2))
        return 0
    root = os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.dirname(manifest_path)
    doc = json.load(open(manifest_path, encoding="utf-8"))
    files = doc.get("files", [])
    problems = []
    for item in files:
        rel = item.get("path", "")
        expected = item.get("sha256", "")
        # prevent path escape
        target = os.path.realpath(os.path.join(root, rel))
        if not target.startswith(os.path.realpath(root) + os.sep) and target != os.path.realpath(root):
            problems.append(rel + " (path escape rejected)")
            continue
        if not os.path.isfile(target):
            problems.append(rel + " (missing)")
            continue
        if expected and sha256(target) != expected:
            problems.append(rel + " (sha256 mismatch)")
    backup_status = "PASS" if files and not problems else ("FAIL" if problems else "NOT_TESTED")
    print(json.dumps({
        "backup_id": doc.get("backup_id", ""),
        "backup_status": backup_status,
        "restore_status": "NOT_TESTED",
        "scope": doc.get("scope", []),
        "files_checked": len(files),
        "problems": problems[:10],
        "note": NOTE,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
