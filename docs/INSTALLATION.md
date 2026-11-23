# Installation & Setup Guide for PokéBonk Zero

This guide walks you through installing and running **PokéBonk Zero** on the **M5Stack CardputerZero** (Raspberry Pi CM0).

---

## Method 1: Install via CardputerZero AppStore (Recommended)

1. Connect your CardputerZero to Wi-Fi.
2. Open the **AppStore** app from the `APPLaunch` desktop menu.
3. Search for `PokéBonk Zero` under the **Games** category.
4. Press **Enter** to install. The launcher icon will automatically appear in your main games launcher!

---

## Method 2: Install via Debian `.deb` Package

If you have downloaded the release `.deb` file directly from GitHub:

```bash
# 1. Download the latest arm64 package
wget https://github.com/forest/pokebonk-cardputerzero/releases/latest/download/pokebonk-zero_1.0.0_arm64.deb

# 2. Install using apt (resolves all WPE WebKit and ALSA dependencies automatically)
sudo apt update
sudo apt install ./pokebonk-zero_1.0.0_arm64.deb -y

# 3. Launch from terminal or APPLaunch menu
pokebonk-zero
```

---

## Method 3: Build & Install from Source

If you want to contribute or build the package yourself on your CardputerZero or cross-compilation environment:

### Prerequisites:
Ensure your system has the required build and runtime dependencies:
```bash
sudo apt update
sudo apt install -y \
    cog \
    libwpe-backend-fdo-1.0-1 \
    alsa-utils \
    python3 \
    python3-pip \
    curl \
    git \
    build-essential
```

### Installation Steps:
```bash
# 1. Clone repository
git clone https://github.com/forest/pokebonk-cardputerzero.git /tmp/pokebonk-src
cd /tmp/pokebonk-src

# 2. Run install script
sudo mkdir -p /opt/pokebonk-cardputerzero
sudo cp -r * /opt/pokebonk-cardputerzero/
sudo chmod +x /opt/pokebonk-cardputerzero/src/runtime/*.sh

# 3. Install desktop entry and launcher symlink
sudo cp packaging/debian/pokebonk-cz.desktop /usr/share/applications/
sudo ln -sf /opt/pokebonk-cardputerzero/src/runtime/cz-launcher.sh /usr/local/bin/pokebonk-zero

# 4. Initialize local assets & run
pokebonk-zero
```

---

## Verification & First Launch

On first launch:
1. The game checks for updates in the background.
2. The initial boot screen appears on the 1.9" LCD.
3. You can use the physical 46-key keyboard (`WASD` + `Space`) or plug in any USB/Bluetooth gamepad.
4. Press `Tab` or `Select` on your gamepad to verify on-device brightness and volume settings.
