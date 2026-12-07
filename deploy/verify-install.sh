#!/usr/bin/env bash
# 验证知识包安装：逐文件读回比对（不只 SKILL.md），并核对登记中的 AI 执行状态
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${GDMP_KNOWLEDGE_HOME:-$ROOT/.installed}"
VER="$(tr -d '[:space:]' < "$ROOT/VERSION")"
DEST="$HOME_DIR/$VER"

[ -f "$DEST/SKILL.md" ] || { echo "NOT INSTALLED" >&2; exit 1; }
for item in SKILL.md manifest.yaml ENGINEERING_STANDARDS.md CAPABILITY_MATRIX.md references runbooks audit skills schemas examples scripts; do
  if [ -d "$ROOT/$item" ]; then
    diff -r -q -x __pycache__ -x '*.pyc' "$ROOT/$item" "$DEST/$item" >/dev/null || { echo "content mismatch: $item" >&2; exit 1; }
  else
    cmp -s "$ROOT/$item" "$DEST/$item" || { echo "content mismatch: $item" >&2; exit 1; }
  fi
done
echo "content: OK"
python3 - "$HOME_DIR/install-registry.json" "$VER" <<'PY'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
assert d.get("name") == "gdmp-master", "registry name mismatch"
assert d.get("version") == sys.argv[2], "registry version mismatch"
assert d.get("ai_execution") == "not_enabled", "registry ai_execution mismatch"
assert d.get("native_skill_runtime") is False, "registry runtime mismatch"
print("registry:", d["name"], d["version"], "ai_execution:", d["ai_execution"])
PY
