#!/usr/bin/env bash
# gdmp-master 版本化知识包安装（不注册 AI 运行时）
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
HOME_DIR="${GDMP_KNOWLEDGE_HOME:-$ROOT/.installed}"
VER="$(tr -d '[:space:]' < "$ROOT/VERSION")"

if [[ ! "$VER" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "VERSION 不是语义化版本: $VER" >&2
  exit 1
fi
[ -f "$ROOT/dist/SHA256SUMS" ] || { echo "缺少 dist/SHA256SUMS，请先打包" >&2; exit 1; }
(cd "$ROOT/dist" && sha256sum -c SHA256SUMS) || { echo "校验失败" >&2; exit 1; }

DEST="$HOME_DIR/$VER"
mkdir -p "$DEST"
cp -R "$ROOT/references" "$ROOT/runbooks" "$ROOT/audit" "$ROOT/skills" "$ROOT/schemas" \
      "$ROOT/examples" "$ROOT/SKILL.md" "$ROOT/manifest.yaml" \
      "$ROOT/ENGINEERING_STANDARDS.md" "$ROOT/CAPABILITY_MATRIX.md" "$DEST/"
mkdir -p "$DEST/scripts"
( cd "$ROOT/scripts" && tar --exclude='__pycache__' --exclude='*.pyc' -cf - . ) | ( cd "$DEST/scripts" && tar -xf - )
printf '{"name":"gdmp-master","version":"%s","installed_at":"%s","path":"%s","ai_execution":"not_enabled","native_skill_runtime":false}\n' \
  "$VER" "$(date -Is)" "$DEST" > "$HOME_DIR/install-registry.json"
echo "installed knowledge package: $DEST"
echo "NOTE: GDMP has no AI Skill runtime; files installed != AI execution enabled."
