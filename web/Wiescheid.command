#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
url=http://127.0.0.1:5196
if /usr/bin/curl -fsS "$url/scene/status" 2>/dev/null | /usr/bin/grep -q '"phase"'; then
  open "$url/"
  exit 0
fi
if [[ ! -x node_modules/.bin/vite ]]; then npm ci; fi
(
  for attempt in {1..45}; do
    if /usr/bin/curl -fsS "$url/scene/status" >/dev/null 2>&1; then
      open "$url/"
      break
    fi
    sleep 1
  done
) &
exec npm run dev
