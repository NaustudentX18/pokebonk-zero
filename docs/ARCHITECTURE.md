# Technical Architecture & Hardware Pipeline

This document explains the deep technical architecture of PokéBonk Zero running on the **M5Stack CardputerZero**.

---

## 1. Hardware Architecture Overview

```
 +-------------------------------------------------------------------------+
 |                         M5Stack CardputerZero                           |
 |                                                                         |
 |  +-----------------------+     +-------------------+   +-------------+  |
 |  | ST7789v3 1.9" IPS LCD |     | Broadcom BCM2837  |   | TCA8418 I2C |  |
 |  | 320x170 @ 60Hz (SPI)  |     | 4x Cortex-A53 1G  |   | 46-Key Pad  |  |
 |  +-----------▲-----------+     | VideoCore IV GPU  |   +------▲------+  |
 |              |                 +---------▲---------+          |         |
 |              | (DRM/KMS fb)              | (Mesa VC4)         | (evdev) |
 +--------------|---------------------------|--------------------|---------+
                |                           |                    |
 +--------------|---------------------------|--------------------|---------+
 |              |     Linux Kernel 6.6+     |                    |         |
 |   [st7789v_m5stack.ko]             [vc4-kms-v3d]      [tca8418_keypad]  |
 +--------------▲---------------------------▲--------------------▲---------+
                |                           |                    |
 +--------------|---------------------------|--------------------|---------+
 |              |       User-Space Runtime  |                    |         |
 |              +-------------+-------------+                    |         |
 |                            |                                  |         |
 |            [WPE WebKit / Cog Kiosk Engine]                    |         |
 |            • Direct EGL/GLES2 hardware compositing            |         |
 |            • Memory footprint: ~80MB (vs 350MB Electron)      |         |
 |            • Embedded WebGL 3D execution                      |         |
 |                            ▲                                  |         |
 |                            | (HTML5 Gamepad / Keyboard)       |         |
 |            +---------------+----------------------------------+         |
 |            |                                                            |
 |     [cz-controls.js] ◄── Input Adapter & Gamepad Bridge                 |
 |     • Bluetooth HID Gamepads (8BitDo, Xbox, PS4)                        |
 |     • USB Gamepads via USB-C OTG Host                                   |
 |     • Physical 46-Key Matrix Keypad                                     |
 |                                                                         |
 |     [cardputerzero.css] ◄── Responsive 320x170 Micro-HUD                |
 |     [local-backend.js]  ◄── Offline Save Sandbox & Progress Persistence |
 +-------------------------------------------------------------------------+
```

---

## 2. Memory Optimization for 512MB RAM

The Raspberry Pi Compute Module 0 (CM0) possesses 512MB of total LPDDR2 memory:

```
[0 MB]--------------------[384 MB]--------------------[512 MB]
       System Linux + Apps         VideoCore IV GPU (gpu_mem)
       • Linux Kernel: ~65 MB      • 3D Textures & Meshes: ~75 MB
       • Cog / WPE WebKit: ~85 MB  • Framebuffers & Shaders: ~35 MB
       • PokéBonk JS Engine: ~45 MB
       • Free / Buffer: ~189 MB
```

By leveraging **WPE WebKit** instead of Electron or full Chromium, the game runs comfortably within memory bounds with zero memory swap thrashing, maintaining steady frame delivery during intense horde combat.

---

## 3. Audio & Hardware Daemon Pipeline

* **Sound Codec:** Everest Semi ES8389 audio codec on I2S.
* **Linux Driver:** Standard ALSA driver with hardware volume attenuation.
* **Volume Control:** The `cz-settings-daemon.py` service communicates with `amixer` to provide smooth, on-the-fly volume changes from the in-game settings drawer.
* **Backlight:** ST7789v3 backlight is modulated through the M5IOE1 PWM expander, exposed at `/sys/class/backlight/pwm_bl_m5stack`.
