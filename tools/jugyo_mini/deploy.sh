#!/bin/bash
# じゅぎょうログ（mini・実名版）を mini に入れる／更新する。mini 上で実行する。
#   ~/booking-trends-board を最新にして、tools/jugyo_mini/*.py を ~/jugyo-log/app/ へコピーし、
#   LaunchAgent jp.yuuki.jugyo-log（server.py・Tailscale IP の 8898 だけで待ち受け）を入れ直す。
#   データ（~/jugyo-log/data/notes.json）には触らない。
set -euo pipefail
REPO="$HOME/booking-trends-board"
APP="$HOME/jugyo-log/app"
LABEL=jp.yuuki.jugyo-log
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
BIND="${JUGYO_BIND:-100.89.16.80}"
PORT="${JUGYO_PORT:-8898}"

git -C "$REPO" pull --rebase --autostash -q
mkdir -p "$APP" "$HOME/jugyo-log/data" "$HOME/jugyo-log/logs"
chmod 700 "$HOME/jugyo-log" "$HOME/jugyo-log/data"
cp "$REPO"/tools/jugyo_mini/*.py "$REPO"/tools/jugyo_mini/*.mjs "$APP/"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>$LABEL</string>
<key>ProgramArguments</key><array>
<string>/usr/bin/python3</string><string>$APP/server.py</string>
<string>--bind</string><string>$BIND</string><string>--port</string><string>$PORT</string>
</array>
<key>RunAtLoad</key><true/>
<key>KeepAlive</key><true/>
<key>WorkingDirectory</key><string>$APP</string>
<key>EnvironmentVariables</key><dict><key>PATH</key><string>/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin</string></dict>
<key>StandardOutPath</key><string>$HOME/jugyo-log/logs/server.log</string>
<key>StandardErrorPath</key><string>$HOME/jugyo-log/logs/server.log</string>
</dict></plist>
EOF
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
sleep 1
launchctl bootstrap "gui/$(id -u)" "$PLIST"
sleep 3
curl -s -o /dev/null -w "jugyo-log http %{http_code}\n" "http://$BIND:$PORT/"
