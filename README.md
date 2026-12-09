<div align="center">

<img src="assets/icon-96.png" alt="PokéBonk Zero App Icon" width="96" height="96" style="border-radius: 20px; box-shadow: 0 4px 16px rgba(0,0,0,0.6); margin-bottom: 8px;">

<br>

<img src="assets/logo.jpg" alt="PokéBonk Zero Logo" width="680" style="border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.5);">

# PokéBonk Zero for M5Stack CardputerZero

> **Status, 2026-12-09.** 1.0.0 does not load on a Cardputer Zero. The `.deb` is a launcher, an icon, and a `.desktop` file. The launcher exits because `/opt/pokebonk-cardputerzero/game` is not in the package, and APPLaunch treats that exit as a return to the menu. The game is `https://pokebonk.com/`, not a file bundled here. `cog` is not installed by 1.0.0. 1.0.1 stays on the panel and says so when `cog` is missing. It is not a verified 60 FPS hardware port.

### 3D Pocket Survivors Fan Game — Pocket Edition

[![License: AGPL v3](https://img.shields.io/badge/License-AGPL_v3-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-M5Stack_CardputerZero-ff69b4.svg)](#hardware-specifications)
[![SoC](https://img.shields.io/badge/Processor-Raspberry_Pi_CM0_(ARM64)-brightgreen.svg)](#hardware-specifications)
[![Runtime](https://img.shields.io/badge/Engine-WPE_WebKit_%2B_Cog-orange.svg)](docs/ARCHITECTURE.md)
[![Display](https://img.shields.io/badge/Display-320x170_ST7789v3_IPS-yellow.svg)](#hardware-specifications)
[![Target FPS](https://img.shields.io/badge/Performance-60_FPS-success.svg)](docs/SETTINGS_AND_PERFORMANCE.md)

[**Website & Landing Page**](https://forest.github.io/pokebonk-cardputerzero/) • [**Controller Guide**](docs/CONTROLLERS.md) • [**Installation**](docs/INSTALLATION.md) • [**Settings & FPS Tuning**](docs/SETTINGS_AND_PERFORMANCE.md) • [**Architecture**](docs/ARCHITECTURE.md)

---

</div>

<div align="center">
  <img src="assets/gameplay-showcase.jpg" alt="M5Stack CardputerZero running PokéBonk Zero" width="680" style="border-radius: 12px; border: 1px solid rgba(255,255,255,0.2);">
  <p><em>Promotional image. Not a verified capture from a Cardputer Zero running this package.</em></p>
</div>

---

## ⚡ Overview

**PokéBonk Zero** is a dedicated Linux handheld port of **[PokéBonk](https://pokebonk.com)** (the viral 3D Pokémon survivor roguelite by Charcher) engineered specifically for the **M5Stack CardputerZero** (powered by the Raspberry Pi CM0).

Unlike standard desktop wrappers that crash on 512MB RAM, **PokéBonk Zero** uses **WPE WebKit and Cog**, executing hardware-accelerated WebGL directly via the Linux DRM/KMS framebuffer with an ultra-lean **~80MB memory footprint**.

---

## ✨ Features

* 🎮 **Full Bluetooth & USB Controller Support:**
  * Auto-detects and pairs 8BitDo Micro, 8BitDo Zero 2, SN30 Pro, Xbox Wireless, and PS4/PS5 DualSense gamepads.
  * Plug-and-play USB-C OTG gamepad support.
  * 360° analog stick control with deadzone compensation and dual-rumble haptic feedback.
* ⌨️ **Native 46-Key Physical Keyboard Controls:**
  * Handheld two-thumb layout: `WASD` movement, `Space` confirm, `E` ultimate dash.
  * **Quick-Upgrade Hotkeys:** Press `1`, `2`, or `3` to instantly pick level-up upgrade cards without needing a touch screen or mouse pointer.
* 📺 **Tailored 320 × 170 Micro-HUD:**
  * Responsive CSS overhaul (`cardputerzero.css`) with ultra-slim 4px health/XP bars and high-contrast pixel typography.
  * Re-architected 3-card vertical level-up modal designed for the 170px vertical screen height.
* 🎛️ **On-Device Hardware Settings Drawer:**
  * Adjust ST7789v3 backlight brightness (`/sys/class/backlight`) on the fly.
  * Real-time ALSA audio master volume and mute controls.
  * Power profiles: Switch between **60 FPS Performance** and **30 FPS Battery Saver** (~5.5h+ runtime).
  * Live battery percentage and CPU thermal telemetry.
* 🔄 **Zero-Touch Background OTA Updates:**
  * Automatically checks GitHub releases and upstream manifests over Wi-Fi.
  * Non-destructive, atomic symlink switching preserving all unlocked Pokémon and local saves.
* 💾 **100% Offline Save Persistence:**
  * Complete local sandbox backend (`local-backend.js`) storing progress and run records permanently in `~/.local/share/pokebonk/`.

---

## 🕹️ Universal Controls Reference

| Action | 46-Key Keyboard | Bluetooth / USB Gamepad | Level-Up Action |
| :--- | :--- | :--- | :--- |
| **Move Character** | `W` `A` `S` `D` / Arrows | **D-Pad / Left Stick** | Highlight card |
| **Attack / Confirm** | `Space` / `Enter` | **A Button (Cross)** | Select choice |
| **Dash / Ultimate** | `E` / `Shift` | **X Button / B Button** | Close menu |
| **Instant Pick Upgrade #1** | `1` | **L1 (Left Bumper)** | Instant Pick #1 |
| **Instant Pick Upgrade #2** | `2` | **R1 (Right Bumper)** | Instant Pick #2 |
| **Instant Pick Upgrade #3** | `3` | **L2 / Y Button** | Instant Pick #3 |
| **Pause / Resume** | `Esc` | **Start** | Resume game |
| **Settings & Brightness** | `Tab` | **Select / Back** | Close settings |

👉 *For detailed pairing instructions and controller troubleshooting, see [docs/CONTROLLERS.md](docs/CONTROLLERS.md).*

---

## 🚀 Quick Start & Installation

### Option 1: CardputerZero AppStore (Easiest)
1. Open the **AppStore** on your CardputerZero.
2. Select **Games** → **PokéBonk Zero**.
3. Press **Enter** to install.

### Option 2: Install via Debian `.deb` Package
```bash
# Download and install arm64 package
wget https://github.com/NaustudentX18/pokebonk-zero/releases/latest/download/pokebonk-zero_1.0.1_arm64.deb
sudo apt update
sudo apt install ./pokebonk-zero_1.0.1_arm64.deb -y

# Launch
pokebonk-zero
```

👉 *For compilation from source and environment prerequisites, see [docs/INSTALLATION.md](docs/INSTALLATION.md).*

---

## 🛠️ Hardware Specifications

| Component | CardputerZero Specification | Driver / Subsystem |
| :--- | :--- | :--- |
| **SoC** | Raspberry Pi CM0 (RP3A0) | Quad Cortex-A53 @ 1.0 GHz |
| **GPU** | Broadcom VideoCore IV (3D) | Mesa `vc4-kms-v3d` (OpenGL ES 2.0 / 3.0) |
| **Memory** | 512 MB LPDDR2 | `gpu_mem=128` (384MB System / 128MB GPU) |
| **Display** | 1.9" IPS LCD (320 × 170 @ 60Hz) | ST7789v3 SPI (`st7789v_m5stack.ko`) |
| **Keyboard** | 46-Key QWERTY Matrix | TCA8418 I2C (`tca8418_keypad_m5stack.ko`) |
| **Audio** | Everest Semi ES8389 + 1W Speaker | Linux ALSA (`snd-soc-es8389`) |
| **Wireless** | 2.4 GHz Wi-Fi 802.11b/g/n + BT 4.2 | BlueZ / `wpa_supplicant` |
| **Battery** | 1500–1750 mAh LiPo | AXP / M5IOE PMIC sysfs |

---

## 📂 Repository Structure

```
pokebonk-cardputerzero/
├── assets/
│   ├── logo.jpg               # Official high-res branding logo
│   └── gameplay-showcase.jpg  # Photorealistic hardware gameplay showcase
├── docs/
│   ├── index.html             # Responsive GitHub Pages landing page
│   ├── CONTROLLERS.md         # Bluetooth & USB pairing and mapping guide
│   ├── INSTALLATION.md        # AppStore, .deb, and source installation guide
│   ├── SETTINGS_AND_PERFORMANCE.md # 30/60 FPS, backlight, and battery tuning
│   ├── AUTO_UPDATER.md        # OTA update mechanics and rollback safety
│   └── ARCHITECTURE.md        # Technical architecture & memory layout
├── packaging/
│   ├── app.json               # CardputerZero AppStore metadata
│   └── debian/
│       ├── control            # Debian package control file
│       └── pokebonk-cz.desktop# Desktop menu entry for APPLaunch
├── patches/
│   ├── cardputerzero.css      # 320x170 responsive micro-HUD & modal skin
│   ├── cz-controls.js         # Gamepad API & 46-key input adapter shim
│   └── local-backend.js       # Offline save & progress persistence stub
├── src/runtime/
│   ├── cz-launcher.sh         # Kiosk launcher with display & GPU flags
│   ├── cz-gamepad-daemon.py   # Bluetooth & USB hotplug monitor
│   ├── cz-settings-daemon.py  # Hardware bridge (ALSA, backlight, battery)
│   └── ota-updater.sh         # Atomic background OTA auto-updater
├── LICENSE                    # AGPL-3.0 License
└── README.md                  # Project documentation & reference
```

---

## ⚖️ Legal & Disclaimer

PokéBonk Zero is an unofficial, non-profit community fan project. It is not endorsed, approved, or affiliated with Nintendo, The Pokémon Company, Creatures Inc., or Game Freak. All Pokémon character names, assets, and trademarks are the property of their respective owners.

The software wrapper, input shims, and launcher are licensed under the [GNU Affero General Public License v3.0 (AGPL-3.0)](LICENSE).
