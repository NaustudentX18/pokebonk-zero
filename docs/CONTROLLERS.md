# Bluetooth & USB Controller Guide for PokéBonk Zero

PokéBonk Zero features native support for external controllers on the **M5Stack CardputerZero**, turning your handheld cyberdeck into a pocket arcade console.

---

## 1. Supported Controllers

The integrated controller shim and daemon support all standard HID and gamepad protocols:

| Controller Model | Connection Type | Pairing Mode | Recommended Notes |
| :--- | :--- | :--- | :--- |
| **8BitDo Micro** | Bluetooth | `D-Input` (Start in D mode) | **Perfect match!** Micro size matches the CardputerZero. |
| **8BitDo Zero 2** | Bluetooth | `X-Input` or `D-Input` | Hold `Start + X` or `Start + B` to pair. |
| **8BitDo SN30 Pro / Pro 2** | Bluetooth / USB-C | `X-Input` / Switch Mode | Full analog sticks and rumble support. |
| **Xbox Wireless Controller** | Bluetooth / USB-C | Standard Bluetooth Sync | Plug-and-play over BlueZ. |
| **DualShock 4 / DualSense** | Bluetooth / USB-C | `Share + PS Button` | Plug-and-play with vibration feedback. |
| **Generic USB Arcade / Gamepad** | USB-C OTG Host | Plug-and-play | Connect directly to the top USB-C port. |

---

## 2. Pairing Bluetooth Controllers

You can pair any Bluetooth controller directly using `bluetoothctl` in the terminal, or through the CardputerZero system menu:

### Step-by-Step Bluetooth Pairing:
1. Put your controller into **Pairing Mode** (LEDs blinking rapidly).
2. Open the terminal or SSH into your CardputerZero:
   ```bash
   bluetoothctl
   ```
3. Run the following commands:
   ```text
   power on
   agent on
   default-agent
   scan on
   ```
4. Look for your controller's MAC address (e.g. `E4:17:D8:1A:2B:3C 8BitDo Micro`):
   ```text
   pair E4:17:D8:1A:2B:3C
   trust E4:17:D8:1A:2B:3C
   connect E4:17:D8:1A:2B:3C
   ```
5. Once paired and trusted, your controller will **auto-reconnect** whenever powered on while PokéBonk is running!

---

## 3. USB-C Controller Setup

* Plug your USB gamepad into the CardputerZero's **USB-C OTG Host** port.
* The `cz-gamepad-daemon.py` daemon immediately detects the USB device via Linux `evdev` and passes input to WPE WebKit.
* A toast message (`Connected: USB Gamepad`) will briefly display on the bottom of the screen.

---

## 4. Default Controller Button Mapping

```
                       [ L1: Upgrade #1 ]    [ R1: Upgrade #2 ]
                       [ L2: Upgrade #3 ]    [ R2: Special    ]

             [ D-PAD ]                              [ (Y) Upgrade #3 ]
          ▲ Move Up                           [ (X) Dash/Ultimate ]  [ (B) Cancel/Dash ]
     ◄ Left     ► Right                             [ (A) Attack/Confirm ]
          ▼ Move Down
                                [ Select ]       [ Start ]
                              (Settings)        (Pause Menu)
```

| Physical Button | Game Action | Level-Up Action |
| :--- | :--- | :--- |
| **D-Pad / Left Stick** | Character Movement (360°) | Navigate choices |
| **A Button (Cross)** | Primary Attack / Confirm | Select highlighted choice |
| **B Button (Circle)** | Dash / Cancel | Close menu |
| **X Button (Square)** | Ultimate Move | Select choice #2 |
| **Y Button (Triangle)** | Stats / Toggle | Select choice #3 |
| **L1 (Bumper)** | — | **Instant Pick: Card #1** |
| **R1 (Bumper)** | — | **Instant Pick: Card #2** |
| **L2 (Trigger)** | — | **Instant Pick: Card #3** |
| **Start** | Pause / Resume | Resume match |
| **Select** | Open On-Device Settings Drawer | Close settings |

---

## 5. Vibration / Haptic Feedback

For gamepads equipped with rumble motors (such as 8BitDo SN30, Xbox, DualSense), PokéBonk Zero triggers subtle dual-rumble impulses when:
* Taking heavy damage from wild Pokémon.
* Unleashing your Ultimate Attack.
* Selecting level-up upgrade cards.
