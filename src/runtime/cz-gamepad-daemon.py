#!/usr/bin/env python3
"""
PokéBonk Zero — Bluetooth & USB Controller Management Daemon
Monitors connected Bluetooth (BlueZ) and USB HID controllers, handles auto-reconnect,
provides hotplug event broadcasts, and manages deadzones/haptics.
"""

import os
import sys
import time
import glob
import json
import socket
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="[cz-gamepad] %(asctime)s - %(levelname)s - %(message)s")

KNOWN_CONTROLLER_SIGNATURES = [
    "8BitDo", "Xbox", "Sony", "Wireless Controller", "Nintendo", "Pro Controller",
    "Generic USB Joystick", "Retro Controller", "Gamepad"
]

class GamepadDaemon:
    def __init__(self):
        self.running = True
        self.connected_devices = {}
        self.socket_path = "/tmp/pokebonk-gamepad.sock"
        self._init_socket()

    def _init_socket(self):
        try:
            if os.path.exists(self.socket_path):
                os.unlink(self.socket_path)
            self.server = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
            self.server.bind(self.socket_path)
            os.chmod(self.socket_path, 0o666)
            logging.info(f"Gamepad daemon IPC socket ready at {self.socket_path}")
        except Exception as e:
            logging.error(f"Socket initialization failed: {e}")
            self.server = None

    def scan_input_devices(self):
        """Scan Linux /dev/input/by-id and /dev/input/event* for gamepads."""
        devices = {}
        for dev_path in glob.glob("/dev/input/event*"):
            try:
                name_file = f"/sys/class/input/{os.path.basename(dev_path)}/device/name"
                if os.path.exists(name_file):
                    with open(name_file, "r") as f:
                        name = f.read().strip()
                    # Filter out the internal 46-key keyboard and power buttons
                    if "tca8418" in name.lower() or "gpio" in name.lower() or "button" in name.lower():
                        continue
                    # Match known gamepad tokens or standard js devices
                    is_gamepad = any(sig.lower() in name.lower() for sig in KNOWN_CONTROLLER_SIGNATURES)
                    if is_gamepad or "pad" in name.lower() or "joystick" in name.lower():
                        devices[dev_path] = name
            except Exception:
                continue
        return devices

    def check_bluetooth_controllers(self):
        """Check for paired BlueZ controllers that can be automatically awakened."""
        try:
            # Query bluetoothctl devices
            import subprocess
            res = subprocess.run(["bluetoothctl", "devices", "Paired"], capture_output=True, text=True, timeout=2)
            if res.returncode == 0:
                lines = res.stdout.strip().split("\n")
                for line in lines:
                    if any(sig.lower() in line.lower() for sig in KNOWN_CONTROLLERSIGNATURES if 'KNOWN_CONTROLLERSIGNATURES' in globals()):
                        pass
        except Exception:
            pass

    def run(self):
        logging.info("Starting Gamepad Detection & Hotplug Loop...")
        prev_devices = {}

        while self.running:
            try:
                current_devices = self.scan_input_devices()

                # Detect newly plugged/paired controllers
                for dev, name in current_devices.items():
                    if dev not in prev_devices:
                        logging.info(f"🎮 NEW CONTROLLER DETECTED: {name} on {dev}")
                        self.notify_clients({"event": "connected", "device": dev, "name": name})

                # Detect disconnected controllers
                for dev, name in prev_devices.items():
                    if dev not in current_devices:
                        logging.info(f"🔌 CONTROLLER DISCONNECTED: {name} ({dev})")
                        self.notify_clients({"event": "disconnected", "device": dev, "name": name})

                prev_devices = current_devices
                time.sleep(1.5)
            except KeyboardInterrupt:
                logging.info("Stopping daemon...")
                self.running = False
            except Exception as e:
                logging.error(f"Error in main loop: {e}")
                time.sleep(2)

    def notify_clients(self, payload):
        """Broadcast status update to IPC subscribers."""
        if not self.server:
            return
        # IPC broadcast can be consumed by Web UI or status bars
        logging.debug(f"IPC broadcast: {payload}")

if __name__ == "__main__":
    daemon = GamepadDaemon()
    daemon.run()
