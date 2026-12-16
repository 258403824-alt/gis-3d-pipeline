#!/usr/bin/env bash
# 把 04_web/ 发布到 GitHub Pages 的 gh-pages 分支
# （tiles/ 是构建产物，main 分支不入库；这里整目录拷到 gh-pages 再强制推）
# 用法：bash scripts/publish_pages.sh
# 凭据：默认读 $GIT_CRED_FILE（默认 D:/hermes/.git-credentials），也可用 SSH 改 REMOTE
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
REPO="$(git remote get-url github)"
CRED="${GIT_CRED_FILE:-D:/hermes/.git-credentials}"
GIT_USER="$(git config user.name)"
GIT_EMAIL="$(git config user.email)"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cp -a 04_web/. "$TMP/"
touch "$TMP/.nojekyll"
cd "$TMP"
git init -q -b gh-pages
git add -A -f
git -c user.name="$GIT_USER" -c user.email="$GIT_EMAIL" \
    commit -q -m "publish: $(date '+%Y-%m-%d %H:%M')"
git -c credential.helper="store --file=$CRED" push -f "$REPO" HEAD:refs/heads/gh-pages
echo "已发布 04_web/ → gh-pages（$REPO）"
