#!/usr/bin/env bash
# 卸载 gdmp-master 知识包；带路径护栏与 --dry-run。不触碰任何 GDMP 生产资产。
# 高风险操作门禁：卸载前须审批；先备份或登记当前安装；先 --dry-run 预演；仅删除本知识包目录。
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${GDMP_KNOWLEDGE_HOME:-$ROOT/.installed}"
VER="$(tr -d '[:space:]' < "$ROOT/VERSION")"
DEST="$HOME_DIR/$VER"
REG="$HOME_DIR/install-registry.json"

if [[ ! "$VER" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "VERSION 不是语义化版本: $VER" >&2
  exit 1
fi
case "$HOME_DIR" in
  ""|"/"|"."|".."|"$ROOT") echo "GDMP_KNOWLEDGE_HOME 非法: $HOME_DIR" >&2; exit 1 ;;
esac
if [[ "$DEST" != "$HOME_DIR/$VER" || "$DEST" == "/" ]]; then
  echo "目标路径非法: $DEST" >&2
  exit 1
fi
if [ "${1:-}" = "--dry-run" ]; then
  echo "DRY-RUN: would remove $DEST and registry $REG (AI runtime was never enabled)"
  exit 0
fi
if [ -f "$REG" ]; then
  python3 - "$REG" "$VER" <<'PY' || { echo "registry 校验失败，拒绝删除" >&2; exit 1; }
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d.get("name") == "gdmp-master", "name mismatch"
assert d.get("version") == sys.argv[2], "version mismatch"
assert d.get("ai_execution") == "not_enabled", "ai_execution mismatch"
PY
else
  echo "未找到安装登记 $REG，拒绝删除" >&2
  exit 1
fi
if [ -d "$DEST" ]; then
  [ -f "$DEST/SKILL.md" ] || { echo "$DEST 缺少 SKILL.md，拒绝删除" >&2; exit 1; }
  rm -rf -- "$DEST"
fi
rm -f -- "$REG"
echo "removed knowledge package $VER (AI runtime was never enabled)"
