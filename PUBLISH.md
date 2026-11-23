# PokéBonk Zero — CardputerZero Application Store Publish Record

This document records the official packaging, metadata, assets, and submission state for **PokéBonk Zero** on the CardputerZero Application Store.

---

## 1. Application Metadata

* **Display Name:** PokéBonk Zero
* **Package Name:** `pokebonk-zero`
* **Version:** `1.0.0`
* **Revision:** `1.0.0-m5stack1`
* **Architecture:** `arm64` (AArch64)
* **Category:** Games
* **License:** AGPL-3.0
* **Homepage:** <https://github.com/forest/pokebonk-cardputerzero>
* **Maintainer:** forest <forest@localhost>
* **Execution Contract:** WPE WebKit + Cog Kiosk Launcher (`Terminal=false`)

---

## 2. Packaged Artifact

* **Debian Package:** `build/applauncher-packages/pokebonk-zero_1.0.0-m5stack1_arm64.deb`
* **Desktop File:** `/usr/share/APPLaunch/applications/pokebonk-zero.desktop`
* **Launcher Target:** `/usr/share/APPLaunch/bin/cz-launcher.sh`
* **Icon Path:** `/usr/share/APPLaunch/share/images/pokebonk-zero.png`

---

## 3. Hardware Requirements & Permissions

* **Memory:** ~85MB resident RSS (well within the 350MB usable budget).
* **Screen:** 320 × 170 Landscape IPS (ST7789v3 direct DRM/KMS).
* **Audio:** Linux ALSA ES8389 audio codec.
* **Inputs Supported:**
  * 46-key physical keyboard (WASD movement, Space attack, 1/2/3 upgrade picks).
  * Bluetooth HID & USB OTG gamepads (Xbox, 8BitDo, DualShock).

---

## 4. Submission & Verification Checklist

- [x] Executable launcher script (`cz-launcher.sh`) configured with DRM/KMS flags.
- [x] 1:1 square custom game icon generated and staged (`assets/icon.png`).
- [x] `.desktop` file matches exact APPLaunch parser contract (`Terminal=false`).
- [x] Clean non-root installation path under `/usr/share/APPLaunch`.
- [x] Debian package generated via `cz-packager`.
- [ ] Submit package PR via `czdev publish --deb build/applauncher-packages/pokebonk-zero_1.0.0-m5stack1_arm64.deb`.
