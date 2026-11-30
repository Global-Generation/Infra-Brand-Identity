#!/usr/bin/env bash
# Выкладка медиакита партнёров на global-generations.com/mediakit/kit/ (только по «деплой» Лёва).
# Замок (кука ggmk) держит CloudFront Function gg-mediakit-gate из Web-Main-Site
# build/infra/mediakit-gate/publish.sh: сначала он с --live, потом этот скрипт.
# Без --delete: старые файлы не стираем.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f mediakit/index.html && -f mediakit/files/global-generation-mediakit.zip ]] || { echo "сначала uv run --with playwright python src/build_mediakit.py" >&2; exit 1; }
grep -q 'name="robots" content="noindex' mediakit/index.html || { echo "нет noindex" >&2; exit 1; }
if grep -rl $'\u2014' mediakit --include='*.html' --include='*.svg' --include='*.md'; then echo 'em-dash в медиаките' >&2; exit 1; fi
aws s3 sync mediakit/ s3://global-generations-com/mediakit/kit/ --exclude 'manifest.json' \
  --cache-control 'private, max-age=300'
aws cloudfront create-invalidation --distribution-id EA3MCBV8UF6DC --paths '/mediakit/kit*' --query Invalidation.Id --output text
code=$(curl -s -o /dev/null -w '%{http_code}' "https://global-generations.com/mediakit/kit/?v=$(date +%s)")
echo "без куки: $code (ждём 302 на /mediakit)"
[[ "$code" == 302 ]] || { echo "SMOKE FAIL: медиакит открыт без пароля" >&2; exit 1; }
