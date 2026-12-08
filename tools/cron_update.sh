#!/usr/bin/env bash
# Hourly: new/edited 深林之劍，王座之誓 chapters -> MP3 -> Release -> RSS -> push.
export HOME=/usr/local/google/home/linyuwei
export PATH="$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin"
export GH_TOKEN="$(cat "$HOME/.config/gh/cron_token")"
cd "$HOME/.gemini/jetski/scratch/forestprince-podcast" || exit 1
exec 9>/tmp/forestprince-podcast.lock
flock -n 9 || exit 0
{
  echo "=== $(date '+%F %T')"
  git pull -q --rebase || true
  MAX_NEW=12 python3 -u tools/batch.py && python3 -u tools/upload.py && python3 tools/build_feed.py
  if [ -n "$(git status --porcelain)" ]; then
    git add -A && git commit -qm "有聲書自動更新 $(date '+%F %H:%M')" && git push -q && echo pushed
  fi
} >> "$HOME/.gemini/jetski/scratch/forestprince-podcast/cron.log" 2>&1
