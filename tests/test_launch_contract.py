"""Why PokéBonk Zero never stays on screen in APPLaunch.

APPLaunch returns home the moment a Terminal=false child exits. The shipped
launcher exits 1 when /opt/pokebonk-cardputerzero/game is missing, which it
always is: the .deb does not ship a game tree. The real game is the
https://pokebonk.com/ origin, same as the Deck client.
"""

import os
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "src" / "runtime" / "cz-launcher.sh"
DESKTOP = ROOT / "packaging" / "debian" / "pokebonk-cz.desktop"


class LaunchContractTest(unittest.TestCase):
    def test_missing_game_tree_plans_official_origin(self):
        env = os.environ.copy()
        env["HOME"] = "/tmp"
        env["PATH"] = "/usr/bin:/bin"
        env.pop("WAYLAND_DISPLAY", None)
        env.pop("DISPLAY", None)
        result = subprocess.run(
            [str(LAUNCHER), "--plan"],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = result.stdout
        self.assertIn("https://pokebonk.com/", plan)
        self.assertNotIn("file://", plan)
        self.assertNotIn("/opt/pokebonk-cardputerzero/game", plan)

    def test_no_browser_draws_notice_and_exits_clean(self):
        fb = Path("/tmp/pokebonk-zero-fb-test.raw")
        if fb.exists():
            fb.unlink()
        env = os.environ.copy()
        env["HOME"] = "/tmp"
        env["PATH"] = "/usr/bin:/bin"
        env["POKEBONK_FB"] = str(fb)
        env["POKEBONK_NOTICE_SECONDS"] = "0"
        env.pop("WAYLAND_DISPLAY", None)
        env.pop("DISPLAY", None)
        result = subprocess.run(
            [str(LAUNCHER)],
            cwd=ROOT,
            env=env,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        frame = fb.read_bytes()
        self.assertEqual(len(frame), 320 * 170 * 2)
        self.assertNotEqual(frame, b"\x00" * len(frame))


    def test_desktop_exec_is_unique_applaunch_wrapper(self):
        text = DESKTOP.read_text()
        self.assertIn("Exec=bin/pokebonk-zero\n", text)
        self.assertNotIn("cz-launcher.sh", text)
        self.assertNotIn("/opt/pokebonk-cardputerzero", text)


if __name__ == "__main__":
    unittest.main()
