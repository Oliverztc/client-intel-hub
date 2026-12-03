#!/usr/bin/env bash
# 校验 JSON/JSONL -> 重建 data/index.json -> commit -> push origin main
# 注意：input/（原始客户清单，含广告流水）在 .gitignore 中，永不提交。
set -euo pipefail
cd "$(dirname "$0")/.."
python3 scripts/build_index.py
if git ls-files --error-unmatch input >/dev/null 2>&1; then echo "input/ 被跟踪，拒绝推送"; exit 1; fi
git add README.md .gitignore scripts data
if git diff --cached --quiet; then echo "nothing to commit"; exit 0; fi
git -c user.name="Oliverztc" -c user.email="oliverztc@users.noreply.github.com" commit -qm "${1:-data update $(TZ=Asia/Shanghai date +%F)}"
for i in 1 2 3; do git push -q origin main && break || sleep 5; done
echo "pushed: $(git rev-parse --short HEAD)"
