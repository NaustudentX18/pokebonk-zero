#!/bin/sh
# APPLaunch entry for PokéBonk Zero.
# Terminal=false children that exit are treated as "never loaded". Do not
# exit just because /opt/pokebonk-cardputerzero/game is absent. That tree is
# not the game. The game is the https://pokebonk.com/ origin.
set -u

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
URL="${POKEBONK_URL:-https://pokebonk.com/}"
LOG_DIR="${HOME}/.local/share/pokebonk/logs"
LOG="${LOG_DIR}/launch.log"

plan() {
    printf 'url=%s\n' "$URL"
    if command -v cog >/dev/null 2>&1; then
        printf 'browser=cog\n'
        if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ]; then
            printf 'argv=cog --platform=drm %s\n' "$URL"
        else
            printf 'argv=cog %s\n' "$URL"
        fi
    else
        printf 'browser=notice\n'
    fi
}

if [ "${1:-}" = "--plan" ]; then
    plan
    exit 0
fi

mkdir -p "$LOG_DIR"
printf '%s launch url=%s\n' "$(date -Is 2>/dev/null || date)" "$URL" >>"$LOG"

if command -v cog >/dev/null 2>&1; then
    if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -z "${DISPLAY:-}" ]; then
        set -- cog --platform=drm "$URL"
    else
        set -- cog "$URL"
    fi
    printf 'exec %s\n' "$*" >>"$LOG"
    "$@" >>"$LOG" 2>&1 &
    pid=$!
    sleep 1
    if kill -0 "$pid" 2>/dev/null; then
        wait "$pid"
        exit $?
    fi
    printf 'cog exited before the first second; showing notice\n' >>"$LOG"
fi

NOTICE="$HERE/fb_notice.py"
if [ ! -f "$NOTICE" ]; then
    NOTICE=/usr/share/APPLaunch/share/pokebonk-zero/fb_notice.py
fi
if command -v python3 >/dev/null 2>&1 && [ -f "$NOTICE" ]; then
    exec python3 "$NOTICE"
fi

printf 'no cog and no notice renderer; staying up so APPLaunch does not return home\n' >>"$LOG"
sleep "${POKEBONK_NOTICE_SECONDS:-86400}"
exit 0
