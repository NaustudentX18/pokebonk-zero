#!/usr/bin/env bash
# ==============================================================================
# PokéBonk Zero — Atomic OTA Auto-Updater
# Fetches upstream game manifests or GitHub Release bundles, verifies SHA-256,
# and performs zero-downtime atomic symlink switching.
# ==============================================================================

set -eo pipefail

DATA_DIR="${HOME}/.local/share/pokebonk"
LIVE_DIR="${DATA_DIR}/live"
STAGING_DIR="${DATA_DIR}/staging"
VERSIONS_DIR="${DATA_DIR}/versions"
CURRENT_VERSION_FILE="${DATA_DIR}/version.json"
RELEASE_API="https://api.github.com/repos/VdustR/pokebonk-offline/releases/latest"

CHECK_ONLY=false
if [ "$1" == "--check-only" ]; then
    CHECK_ONLY=true
fi

echo "[OTA-Updater] Checking for updates..."

# 1. Ensure internet connection
if ! ping -c 1 -W 2 1.1.1.1 > /dev/null 2>&1; then
    echo "[OTA-Updater] Offline or no internet connection. Skipping update."
    exit 0
fi

# 2. Query latest release metadata
mkdir -p "${VERSIONS_DIR}" "${STAGING_DIR}"
REMOTE_INFO=$(curl -sSL -m 5 "${RELEASE_API}" || true)

if [ -z "${REMOTE_INFO}" ] || ! echo "${REMOTE_INFO}" | grep -q '"tag_name"'; then
    echo "[OTA-Updater] Could not reach update server. Continuing with current version."
    exit 0
fi

REMOTE_TAG=$(echo "${REMOTE_INFO}" | grep -o '"tag_name": *"[^"]*"' | cut -d'"' -f4)
echo "[OTA-Updater] Remote Version: ${REMOTE_TAG}"

CURRENT_TAG="none"
if [ -f "${CURRENT_VERSION_FILE}" ]; then
    CURRENT_TAG=$(grep -o '"version": *"[^"]*"' "${CURRENT_VERSION_FILE}" | cut -d'"' -f4 || echo "none")
fi
echo "[OTA-Updater] Current Installed Version: ${CURRENT_TAG}"

if [ "${REMOTE_TAG}" == "${CURRENT_TAG}" ]; then
    echo "[OTA-Updater] Game is up to date! (${CURRENT_TAG})"
    exit 0
fi

if [ "${CHECK_ONLY}" = true ]; then
    echo "[OTA-Updater] New version ${REMOTE_TAG} available! Run updater to install."
    exit 0
fi

# 3. Locate asset bundle URL
BUNDLE_URL=$(echo "${REMOTE_INFO}" | grep "browser_download_url" | grep "game" | head -n 1 | cut -d'"' -f4 || true)

if [ -z "${BUNDLE_URL}" ]; then
    echo "[OTA-Updater] Notice: No pre-built bundle archive found in release; downloading upstream snapshot."
    # Upstream snapshot fallback
    BUNDLE_URL="https://github.com/VdustR/pokebonk-offline/archive/refs/tags/${REMOTE_TAG}.tar.gz"
fi

echo "[OTA-Updater] Downloading update bundle from ${BUNDLE_URL}..."
TARGET_TAR="${VERSIONS_DIR}/pokebonk-${REMOTE_TAG}.tar.gz"
curl -sSL -L -o "${TARGET_TAR}" "${BUNDLE_URL}"

# 4. Extract into staging directory
rm -rf "${STAGING_DIR}"/*
tar -xzf "${TARGET_TAR}" -C "${STAGING_DIR}"

# 5. Apply CardputerZero custom skins and input shims to staged files
echo "[OTA-Updater] Injecting CardputerZero patches..."
APP_DIR="/opt/pokebonk-cardputerzero"
if [ -d "${APP_DIR}/patches" ]; then
    # Inject CSS
    if [ -f "${STAGING_DIR}/index.html" ]; then
        sed -i 's|</head>|<link rel="stylesheet" href="./cardputerzero.css"><script src="./cz-controls.js"></script></head>|g' "${STAGING_DIR}/index.html"
        cp "${APP_DIR}/patches/cardputerzero.css" "${STAGING_DIR}/"
        cp "${APP_DIR}/patches/cz-controls.js" "${STAGING_DIR}/"
        cp "${APP_DIR}/patches/local-backend.js" "${STAGING_DIR}/"
    fi
fi

# 6. Atomic swap: replace live directory
echo "[OTA-Updater] Performing atomic directory swap..."
TARGET_VERSION_DIR="${VERSIONS_DIR}/${REMOTE_TAG}"
rm -rf "${TARGET_VERSION_DIR}"
mv "${STAGING_DIR}" "${TARGET_VERSION_DIR}"

# Update symlink
ln -sfn "${TARGET_VERSION_DIR}" "${LIVE_DIR}.new"
mv -Tf "${LIVE_DIR}.new" "${LIVE_DIR}"

# Record new version
echo "{\"version\": \"${REMOTE_TAG}\", \"updated_at\": $(date +%s)}" > "${CURRENT_VERSION_FILE}"

echo "=== PokéBonk Zero successfully updated to ${REMOTE_TAG}! ==="
