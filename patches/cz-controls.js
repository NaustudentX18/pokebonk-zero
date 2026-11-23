/**
 * PokéBonk Zero — Universal Input Adapter & Controller Shim
 * Supports:
 * 1. Physical 46-key QWERTY Matrix (TCA8418 on CardputerZero)
 * 2. Bluetooth Gamepads (8BitDo Micro, 8BitDo Zero 2, SN30, Xbox, DualShock, etc.)
 * 3. USB Gamepads (via USB-C OTG Host port)
 * 4. Micro-HUD & 320x170 Selection Hotkeys (1, 2, 3)
 */

(() => {
  'use strict';

  console.log('[PokéBonk-Zero] Initializing Input Adapter & Gamepad Bridge...');

  // State
  const state = {
    connectedGamepads: new Map(),
    lastPollTime: 0,
    deadzone: 0.22,
    axesState: { x: 0, y: 0 },
    buttonsState: {},
    settingsOpen: false,
    selectedUpgradeIndex: 0,
  };

  // Keyboard mapping for CardputerZero 46-key layout
  const KEY_MAP = {
    // Movement
    'KeyW': 'ArrowUp',
    'KeyA': 'ArrowLeft',
    'KeyS': 'ArrowDown',
    'KeyD': 'ArrowRight',
    // Action / Primary
    'Space': 'KeyZ',      // Confirm / Attack
    'Enter': 'KeyZ',      // Confirm / Attack
    'KeyE': 'KeyX',        // Dash / Ultimate
    'ShiftLeft': 'KeyX',   // Dash / Ultimate
    // Navigation & Level-up upgrades
    'Digit1': 'Upgrade1',
    'Digit2': 'Upgrade2',
    'Digit3': 'Upgrade3',
    // Menu / Settings
    'Escape': 'Pause',
    'Tab': 'ToggleSettings',
  };

  /**
   * Synthesize key event to game engine
   */
  function dispatchKey(code, type = 'keydown') {
    const event = new KeyboardEvent(type, {
      code: code,
      key: code,
      bubbles: true,
      cancelable: true,
    });
    window.dispatchEvent(event);
  }

  /**
   * Listen to native 46-key physical keyboard
   */
  window.addEventListener('keydown', (e) => {
    // Prevent default scrolling on arrow keys or space
    if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(e.code)) {
      e.preventDefault();
    }

    if (e.code === 'Tab') {
      toggleSettings();
      return;
    }

    if (e.code === 'Digit1') selectUpgrade(0);
    if (e.code === 'Digit2') selectUpgrade(1);
    if (e.code === 'Digit3') selectUpgrade(2);
  }, { capture: true });

  /**
   * Gamepad API: Connection event listeners
   */
  window.addEventListener('gamepadconnected', (e) => {
    const gp = e.gamepad;
    console.log(`[PokéBonk-Zero] Gamepad connected at index ${gp.index}: ${gp.id} (${gp.buttons.length} buttons, ${gp.axes.length} axes)`);
    state.connectedGamepads.set(gp.index, gp);
    notifyControllerToast(`Connected: ${gp.id.split('(')[0].trim().slice(0, 18)}`);
    startPollingLoop();
  });

  window.addEventListener('gamepaddisconnected', (e) => {
    console.log(`[PokéBonk-Zero] Gamepad disconnected from index ${e.gamepad.index}`);
    state.connectedGamepads.delete(e.gamepad.index);
    notifyControllerToast('Controller Disconnected');
  });

  /**
   * Continuous Gamepad Polling Loop (Standard HTML5 Gamepad API)
   */
  let pollingActive = false;
  function startPollingLoop() {
    if (pollingActive) return;
    pollingActive = true;

    function poll(timestamp) {
      const gamepads = navigator.getGamepads ? navigator.getGamepads() : [];
      let anyConnected = false;

      for (let i = 0; i < gamepads.length; i++) {
        const gp = gamepads[i];
        if (!gp) continue;
        anyConnected = true;
        processGamepad(gp);
      }

      if (anyConnected) {
        requestAnimationFrame(poll);
      } else {
        pollingActive = false;
      }
    }

    requestAnimationFrame(poll);
  }

  /**
   * Map standard gamepad inputs to game events
   * Standard Mapping (W3C Gamepad specification):
   * Button 0: A / Cross (Confirm / Primary)
   * Button 1: B / Circle (Cancel / Dash)
   * Button 2: X / Square (Ultimate)
   * Button 3: Y / Triangle (Stats / Special)
   * Button 4: L1 / LB (Upgrade Card 1)
   * Button 5: R1 / RB (Upgrade Card 2)
   * Button 6: L2 / LT (Upgrade Card 3)
   * Button 9: Start (Pause)
   * Button 12: D-Pad Up
   * Button 13: D-Pad Down
   * Button 14: D-Pad Left
   * Button 15: D-Pad Right
   */
  function processGamepad(gp) {
    // 1. Process D-Pad
    checkButton(gp, 12, 'ArrowUp');
    checkButton(gp, 13, 'ArrowDown');
    checkButton(gp, 14, 'ArrowLeft');
    checkButton(gp, 15, 'ArrowRight');

    // 2. Process Analog Sticks with deadzone
    const stickX = Math.abs(gp.axes[0] || 0) > state.deadzone ? gp.axes[0] : 0;
    const stickY = Math.abs(gp.axes[1] || 0) > state.deadzone ? gp.axes[1] : 0;

    handleAnalogAxis(stickX, 'ArrowLeft', 'ArrowRight', 'x');
    handleAnalogAxis(stickY, 'ArrowUp', 'ArrowDown', 'y');

    // 3. Action Buttons
    checkButton(gp, 0, 'Space');      // A: Attack / Confirm
    checkButton(gp, 1, 'KeyX');       // B: Dash / Ultimate
    checkButton(gp, 2, 'KeyX');       // X: Alternate Ultimate
    checkButton(gp, 9, 'Escape');     // Start: Pause

    // 4. Quick-select upgrades on Bumpers
    checkButtonOnce(gp, 4, () => selectUpgrade(0)); // L1 -> Upgrade 1
    checkButtonOnce(gp, 5, () => selectUpgrade(1)); // R1 -> Upgrade 2
    checkButtonOnce(gp, 3, () => selectUpgrade(2)); // Y  -> Upgrade 3
    checkButtonOnce(gp, 8, () => toggleSettings());  // Select -> Settings
  }

  const prevButtons = new Map();
  function checkButton(gp, index, keyCode) {
    const isPressed = gp.buttons[index]?.pressed;
    const keyStateKey = `${gp.index}-${index}`;
    const wasPressed = prevButtons.get(keyStateKey) || false;

    if (isPressed && !wasPressed) {
      dispatchKey(keyCode, 'keydown');
    } else if (!isPressed && wasPressed) {
      dispatchKey(keyCode, 'keyup');
    }

    prevButtons.set(keyStateKey, isPressed);
  }

  function checkButtonOnce(gp, index, callback) {
    const isPressed = gp.buttons[index]?.pressed;
    const keyStateKey = `${gp.index}-${index}-once`;
    const wasPressed = prevButtons.get(keyStateKey) || false;

    if (isPressed && !wasPressed) {
      callback();
      // Optional haptic rumble
      if (gp.vibrationActuator && gp.vibrationActuator.playEffect) {
        gp.vibrationActuator.playEffect('dual-rumble', {
          startDelay: 0,
          duration: 60,
          weakMagnitude: 0.5,
          strongMagnitude: 0.2
        }).catch(() => {});
      }
    }

    prevButtons.set(keyStateKey, isPressed);
  }

  function handleAnalogAxis(val, negativeKey, positiveKey, axisName) {
    const prev = state.axesState[axisName];

    if (val < -0.4 && prev >= -0.4) {
      dispatchKey(negativeKey, 'keydown');
    } else if (val >= -0.4 && prev < -0.4) {
      dispatchKey(negativeKey, 'keyup');
    }

    if (val > 0.4 && prev <= 0.4) {
      dispatchKey(positiveKey, 'keydown');
    } else if (val <= 0.4 && prev > 0.4) {
      dispatchKey(positiveKey, 'keyup');
    }

    state.axesState[axisName] = val;
  }

  /**
   * Level-up upgrade selection helper
   */
  function selectUpgrade(index) {
    console.log(`[PokéBonk-Zero] Hotkey selecting upgrade card #${index + 1}`);
    const cards = document.querySelectorAll('.cz-upgrade-card, [data-upgrade-card]');
    if (cards && cards[index]) {
      cards[index].click();
    }
  }

  /**
   * On-device Settings Drawer toggle
   */
  function toggleSettings() {
    state.settingsOpen = !state.settingsOpen;
    let drawer = document.getElementById('cz-settings-drawer');
    if (!drawer) {
      drawer = createSettingsDrawer();
      document.body.appendChild(drawer);
    }
    drawer.classList.toggle('open', state.settingsOpen);
  }

  function createSettingsDrawer() {
    const d = document.createElement('div');
    d.id = 'cz-settings-drawer';
    d.className = 'cz-settings-drawer';
    d.innerHTML = `
      <div class="cz-settings-header">
        <h2>CardputerZero Settings</h2>
        <span style="font-size:8px;color:#888;">[Tab] Close</span>
      </div>
      <div class="cz-settings-list">
        <div class="cz-setting-row"><span>Display Brightness</span><span class="cz-setting-val">80%</span></div>
        <div class="cz-setting-row"><span>Audio Volume (ALSA)</span><span class="cz-setting-val">75%</span></div>
        <div class="cz-setting-row"><span>Target Frame Rate</span><span class="cz-setting-val">60 FPS</span></div>
        <div class="cz-setting-row"><span>Render Scale</span><span class="cz-setting-val">320x170 (1.0x)</span></div>
        <div class="cz-setting-row"><span>Battery Level</span><span class="cz-setting-val" id="cz-bat-val">92% ⚡</span></div>
        <div class="cz-setting-row"><span>Controllers</span><span class="cz-setting-val" id="cz-pad-val">BT / USB Active</span></div>
      </div>
      <div class="cz-settings-footer">
        <span>PokéBonk v1.4-cz</span>
        <span>WiFi: Connected</span>
      </div>
    `;
    return d;
  }

  function notifyControllerToast(text) {
    let toast = document.getElementById('cz-toast');
    if (!toast) {
      toast = document.createElement('div');
      toast.id = 'cz-toast';
      toast.style.cssText = 'position:fixed;bottom:4px;left:50%;transform:translateX(-50%);background:#ffe600;color:#000;font:800 8px system-ui;padding:2px 8px;border-radius:4px;z-index:99999;box-shadow:0 1px 4px rgba(0,0,0,0.8);';
      document.body.appendChild(toast);
    }
    toast.textContent = text;
    toast.style.display = 'block';
    setTimeout(() => { toast.style.display = 'none'; }, 2500);
  }

  // Auto-init
  if (navigator.getGamepads && navigator.getGamepads().length > 0) {
    startPollingLoop();
  }
})();
