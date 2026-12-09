# PokéBonk Zero handover — 2026-12-09

Next session verifies this on FogoPuter. Do not start by rewriting the launcher. The bounce-back cause is already in the package. The panel has not been seen.

Also read `~/.agents/cpz/HANDOVER.md` and `~/.agents/cpz/OMP.md` before any device command. Those override a remembered IP and the skill's `st7789v` / `/dev/fb1` notes.

## State

| Item | Value |
| :--- | :--- |
| Repo | https://github.com/NaustudentX18/pokebonk-zero |
| Local | `~/Projects/pokebonk-cardputerzero` |
| HEAD | `f4ce889` on `main`, tracking `origin/main` |
| Release | https://github.com/NaustudentX18/pokebonk-zero/releases/tag/v1.0.1 |
| Deb | `pokebonk-zero_1.0.1_arm64.deb` |
| Untracked, do not commit | `src/runtime/cz-kiosk-launcher.py` |

`github.com/forest/pokebonk-cardputerzero` was never the repo. Do not recreate that URL.

## Why it does not load

1.0.0's `.deb` shipped a `.desktop` file, `cz-launcher.sh`, and an icon. The script exits 1 when `/opt/pokebonk-cardputerzero/game/index.html` is missing. That directory was never packaged. APPLaunch runs `Terminal=false` via `execlp` and returns to the menu when the child exits, so the icon looks dead.

The game is `https://pokebonk.com/`. Same rule as `~/Work/projects/pokebonk-deck`: keep that origin. A local file mirror is not the game.

`cz-kiosk-launcher.py` is not a fix. It needs Xvfb, Chromium, and ffmpeg, writes `/dev/fb0` itself, and the old wrapper looked for it under `/opt`, where it is not installed. Leave the file untracked.

## What 1.0.1 changes

- `Exec=bin/pokebonk-zero`, icon `share/images/pokebonk-zero.png`.
- `cog --platform=drm https://pokebonk.com/` when `cog` exists and there is no Wayland or X11 display. A cog exit inside 1 second falls through.
- Otherwise `fb_notice.py` draws a 320×170 notice and stays up. Long Home from APPLaunch sends `SIGINT` and the notice exits. Short `Esc` is not handled yet.
- `Depends: python3`, `Recommends: cog`.

`cog` on this panel is untested. The panel is DRM fbdev emulation, `/dev/fb0` = `panel-mipi-dbid`, 320×170, 16 bpp, RGB offsets 11/5/0, stride 640, frame 108800 bytes. `pwrite`, not an assumed `mmap` flush. Do not hardcode the name `st7789v`.

## Device, last look

Off. `fogo@192.168.4.11` had no route. MAC `f0:40:af:90:71:42` was not in ARP. No ADB. A 600-second SSH watch timed out. Resolve by MAC before install. SSH user `fogo`, key `~/.ssh/id_ed25519`. `APPLaunch.service` is a user service.

## Next session

1. Find the MAC. Snapshot hostname, `/proc/fb`, APPLaunch entries, `command -v cog`, and `dpkg -l pokebonk-zero` before changing anything.
2. If 1.0.0 is installed, record its `Exec` and whether `/opt/pokebonk-cardputerzero/game` exists. That is the on-device confirmation still missing.
3. Install 1.0.1. Restart `systemctl --user restart APPLaunch.service`. Launch from the menu, not from a second fb0 writer.
4. Save `~/.local/share/pokebonk/logs/launch.log` and a framebuffer capture. The pass condition without cog is a notice that stays up. The pass condition for the game is the site on the panel. Do not report the second until the capture shows it.
5. Do not apt-install Chromium. Ask before installing `cog` if it is a large pull.
6. Do not `czdev publish` or `cpz-publish`. Store submission was not requested.

Rebuild on the sleeper, if the deb is gone:

```bash
./packaging/build-deb.sh
python3 -m unittest tests.test_launch_contract -v
```

Those three tests passed on 2026-12-09 after `f4ce889`. They do not prove the panel.
