#!/usr/bin/env bash
# KimQ video pipelines - one-time setup on a fresh Ubuntu/Debian VM (Muse Secure VM, VPS, Docker).
#   cp .env.example .env && nano .env && bash setup.sh
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ -f "$HERE/.env" ] && { set -a; . "$HERE/.env"; set +a; }
KIMQ_HOME="${KIMQ_HOME:-$HOME/kimq}"
KIMQ_PRIVATE="${KIMQ_PRIVATE:-$HOME/kimq-private}"
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
mkdir -p "$KIMQ_HOME"

echo "== [1/7] System packages"
export DEBIAN_FRONTEND=noninteractive
$SUDO apt-get update -y
$SUDO apt-get install -y --no-install-recommends git curl ca-certificates xz-utils ffmpeg python3 python3-venv python3-pip \
  fontconfig fonts-noto-core fonts-noto-color-emoji fonts-roboto fonts-liberation

echo "== [2/7] Node.js 20"
if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 20 ]; then
  ARCH=$(uname -m); case "$ARCH" in x86_64) NA=x64;; aarch64) NA=arm64;; *) echo "unsupported arch $ARCH"; exit 1;; esac
  NV=v20.18.1
  curl -fsSL "https://nodejs.org/dist/$NV/node-$NV-linux-$NA.tar.xz" | $SUDO tar -xJ -C /usr/local --strip-components=1
fi
node -v

echo "== [3/7] Repos"
clone() { # <github repo> <dir>   (KIMQ_SRC=/path: copy local checkouts instead of cloning, for testing)
  if [ -n "${KIMQ_SRC:-}" ]; then
    mkdir -p "$KIMQ_HOME/$2"
    tar -C "$KIMQ_SRC/$2" --exclude=node_modules --exclude=out --exclude=.git --exclude=videos --exclude=shots --exclude=dist -cf - . | tar -C "$KIMQ_HOME/$2" -xf -
    return
  fi
  [ -n "${GH_TOKEN:-}" ] || { echo "GH_TOKEN missing in .env (needs repo scope for private repos)"; exit 1; }
  local url="https://x-access-token:${GH_TOKEN}@github.com/ThanaLamth/$1.git"
  if [ -d "$KIMQ_HOME/$2/.git" ]; then git -C "$KIMQ_HOME/$2" pull --ff-only; else git clone --depth 50 "$url" "$KIMQ_HOME/$2"; fi
}
clone viral-post---top-comment viral-post-top-comment
clone social-media-simulator zalo-studio
clone top-comment top-comment
clone sfx-meme sfx-meme

echo "== [4/7] Python venv (CPU torch + OmniVoice)"
python3 -m venv "$KIMQ_HOME/.venv"
VPY="$KIMQ_HOME/.venv/bin/python"
"$VPY" -m pip install -U pip wheel
"$VPY" -m pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cpu
"$VPY" -m pip install omnivoice==0.2.1 soundfile numpy telethon edge-tts faster-whisper

echo "== [5/7] Node deps + Chromium"
(cd "$KIMQ_HOME/viral-post-top-comment" && npm install --no-audit --no-fund)
(cd "$KIMQ_HOME/zalo-studio" && npm install --no-audit --no-fund)
(cd "$KIMQ_HOME/zalo-studio/legacy/fake-chat" && npm install --no-audit --no-fund)
(cd "$KIMQ_HOME/viral-post-top-comment" && $SUDO env "PATH=$PATH" npx -y playwright install-deps chromium && npx -y playwright install chromium)

echo "== [6/7] Fonts (Segoe UI / SF Pro -> Noto, emoji -> Noto Color Emoji)"
mkdir -p "$HOME/.config/fontconfig/conf.d"
cp "$HERE/fontconfig/99-kimq.conf" "$HOME/.config/fontconfig/conf.d/"
fc-cache -f >/dev/null

echo "== [7/7] Private bundle (voices + media) -> $KIMQ_PRIVATE"
if [ -d "$KIMQ_PRIVATE/voices" ]; then echo "already there"
else "$VPY" "$HERE/tools/fetch_private.py" "$KIMQ_PRIVATE"; fi
echo "Pre-downloading OmniVoice model..."
"$VPY" -c "from omnivoice import OmniVoice; OmniVoice.from_pretrained('k2-fsa/OmniVoice', device_map='cpu')" >/dev/null

mkdir -p "$HOME/.local/bin"; ln -sf "$HERE/kimq" "$HOME/.local/bin/kimq"; chmod +x "$HERE/kimq"
echo "Done. Run: kimq check"