#!/usr/bin/env bash
# ==============================================================================
# PokéBonk Zero — Smart Launcher Script for M5Stack CardputerZero
# Hardware: Raspberry Pi CM0 (Broadcom VC4), ST7789v3 320x170 LCD, ALSA ES8389
# ==============================================================================

set -eo pipefail

APP_DIR="/opt/pokebonk-cardputerzero"
DATA_DIR="${HOME}/.local/share/pokebonk"
GAME_DIR="${DATA_DIR}/live"
RUNTIME_CONFIG="${DATA_DIR}/config.json"

echo "=== Starting PokéBonk Zero for CardputerZero ==="

# 1. Ensure required data directories exist
mkdir -p "${DATA_DIR}" "${GAME_DIR}" "${DATA_DIR}/saves" "${DATA_DIR}/logs"

# 2. Check if live game assets exist; fallback to packaged default
if [ ! -f "${GAME_DIR}/index.html" ]; then
    echo "[Launcher] Initializing default game assets from package..."
    if [ -d "${APP_DIR}/game" ]; then
        cp -r "${APP_DIR}/game/"* "${GAME_DIR}/"
    else
        echo "[ERROR] No game assets found! Please run the updater or install package assets."
        exit 1
    fi
fi

# 3. Launch background hardware daemons (Settings bridge & Controller monitor)
if ! pgrep -f "cz-settings-daemon.py" > /dev/null; then
    echo "[Launcher] Starting Hardware Settings Daemon..."
    python3 "${APP_DIR}/src/runtime/cz-settings-daemon.py" > "${DATA_DIR}/logs/settings.log" 2>&1 &
fi

if ! pgrep -f "cz-gamepad-daemon.py" > /dev/null; then
    echo "[Launcher] Starting Bluetooth/USB Gamepad Daemon..."
    python3 "${APP_DIR}/src/runtime/cz-gamepad-daemon.py" > "${DATA_DIR}/logs/gamepad.log" 2>&1 &
fi

# 4. Sound & ALSA Audio Setup for ES8389 / 1W Speaker
amixer set Master 75% unmute > /dev/null 2>&1 || true

# 5. Background OTA update check (non-blocking)
if [ -x "${APP_DIR}/src/runtime/ota-updater.sh" ]; then
    echo "[Launcher] Checking for OTA updates in background..."
    "${APP_DIR}/src/runtime/ota-updater.sh" --check-only > "${DATA_DIR}/logs/ota.log" 2>&1 &
fi

# 6. Configure Display & Hardware WebGL Environment for Broadcom VC4 (DRM/KMS / Wayland)
export WEBKIT_FORCE_COMPOSITING_MODE=1
export LIBGL_ALWAYS_SOFTWARE=0
export MESA_DEBUG=0
export WPE_SHELL_MAXIMIZE=1

# Check if running under Wayland, X11, or direct DRM/KMS
if [ -n "${WAYLAND_DISPLAY}" ]; then
    echo "[Launcher] Display Mode: Wayland (${WAYLAND_DISPLAY})"
    PLATFORM_FLAG="--platform=wl"
elif [ -n "${DISPLAY}" ]; then
    echo "[Launcher] Display Mode: X11 (${DISPLAY})"
    PLATFORM_FLAG="--platform=fdo"
else
    echo "[Launcher] Display Mode: Direct Linux DRM/KMS Framebuffer"
    PLATFORM_FLAG="--platform=drm"
fi

# 7. Execute Cog Kiosk Browser
# Parameters:
# --scale=1.0 : Pixel-perfect 320x170
# --bg-color=0f0d1bff : Smooth dark boot splash
TARGET_URL="file://${GAME_DIR}/index.html"

echo "[Launcher] Launching Cog Kiosk Browser at ${TARGET_URL}..."

exec cog \
    ${PLATFORM_FLAG} \
    --scale=1.0 \
    --bg-color="0f0d1bff" \
    "${TARGET_URL}"
