# Settings & Performance Tuning Guide

The **M5Stack CardputerZero** is equipped with a quad-core ARM Cortex-A53 CPU and 512MB RAM. This guide covers how to optimize visual fidelity, battery runtime, and performance.

---

## 1. On-Device Settings Drawer

You can open the on-device hardware drawer anytime during gameplay:
* **Keyboard Hotkey:** Press `Tab`
* **Controller Hotkey:** Press `Select` / `Back`

### Available Controls:
* **Display Brightness:** Adjusted via `/sys/class/backlight/pwm_bl_m5stack/brightness` (10% to 100%).
* **Audio Volume:** Interacts directly with Linux ALSA via `amixer set Master <val>%`.
* **Battery Telemetry:** Shows live percentage and charging status (⚡).
* **CPU Temperature:** Displays current SoC thermal reading.

---

## 2. Performance & Battery Profiles

| Profile Mode | Target FPS | Render Scale | Internal Resolution | Battery Life (1500mAh) | Recommended For |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Performance (Default)** | **60 FPS** | 1.0x | 320 × 170 | ~3.5 hours | Standard combat runs & plugged in |
| **Battery Saver** | **30 FPS** | 0.8x | 256 × 136 (upscaled) | **~5.5+ hours** | Long travel & endurance sessions |
| **Ultra Battery** | **30 FPS** | 0.5x | 160 × 85 (pixel art) | **~7.0 hours** | Low battery emergency |

To set the default profile permanently, edit `~/.local/share/pokebonk/config.json`:
```json
{
  "fps_cap": 60,
  "render_scale": 1.0,
  "vfx_particles": "medium",
  "audio_volume": 75,
  "brightness": 80
}
```

---

## 3. GPU Memory Split (`config.txt`)

Because the CardputerZero has 512MB of shared memory, configuring the VideoCore IV GPU allocation in `/boot/firmware/config.txt` is essential:

```ini
# Recommended GPU Memory Allocation
gpu_mem=128
```
* `gpu_mem=128` gives the VideoCore IV GPU ample texture memory for all 151 3D Pokémon models and shaders, while leaving ~384MB for system Linux processes and the WPE WebKit engine.

---

## 4. Thermal Management

The Raspberry Pi CM0 processor operates comfortably up to 70°C. If temperatures approach 75°C during prolonged intense horde waves:
1. Drop render scale to `0.8x`.
2. Toggle VFX particles to `Low` in the settings drawer.
3. Lower display brightness from 100% to 70%.
