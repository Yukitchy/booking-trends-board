#!/bin/zsh
# codex(ChatGPT画像生成)で透過マークを1点描く: zsh gen.sh <名前> <デザイン指示>
cd ${0:a:h}
P="Use your built-in image generation tool to create ONE square image with a TRANSPARENT background and save it as $1.png in the current directory.
CONTENT: a flat vector emblem/icon (no text, no letters, no numbers anywhere). $2
Style: bold flat vector, thick clean shapes, at most 3 colors: red #E0282F, warm amber #F2A20C, near-black #15161C. No gradients, no shadows, no 3D, no photo, no background shape behind the emblem, generous transparent margin."
codex exec --skip-git-repo-check --sandbox workspace-write "$P" < /dev/null > $1.log 2>&1
ls -la $1.png
