# PokéBonk Zero — Auto-Updater & Upstream Sync

PokéBonk receives frequent balance updates, new Pokémon rosters, and seasonal events from upstream. **PokéBonk Zero** features an atomic OTA (Over-The-Air) update mechanism to keep your handheld in sync without wiping your save files or requiring manual terminal commands.

---

## 1. How Auto-Updates Work

The update cycle is designed to be completely non-destructive:

```mermaid
flowchart TD
    A[Launch Game] --> B{Wi-Fi Active?}
    B -- No --> C[Boot Installed Game Instantly]
    B -- Yes --> D[Query Release Manifest in Background]
    D --> E{New Build Hash Detected?}
    E -- No --> C
    E -- Yes --> F[Download Incremental Bundle]
    F --> G[Verify SHA-256 Checksum]
    G --> H[Inject CardputerZero Patches & CSS]
    H --> I[Atomic Symlink Swap live.new -> live]
    I --> J[Notify Player & Hot-Reload]
```

1. **Background Discovery:** When Wi-Fi is connected, `ota-updater.sh` queries the release feed for a new release tag or asset digest.
2. **Safe Staging:** Incoming assets are extracted to `~/.local/share/pokebonk/staging/`. The current game never freezes or corrupts mid-download.
3. **Patch Injection:** The updater automatically re-injects `cardputerzero.css`, `cz-controls.js`, and `local-backend.js` into the updated build.
4. **Atomic Symlink Switching:** The directory symlink `~/.local/share/pokebonk/live` is swapped atomically.
5. **Preserved Save Data:** All unlocked Pokémon, high scores, coins, and settings are stored separately in `~/.local/share/pokebonk/saves/` and `localStorage`, meaning **updates never touch your save data**.

---

## 2. Triggering Updates Manually

You can check for and trigger updates anytime from the command line:

```bash
# Check if a new version is available without downloading
/opt/pokebonk-cardputerzero/src/runtime/ota-updater.sh --check-only

# Force an immediate update & asset rebuild
/opt/pokebonk-cardputerzero/src/runtime/ota-updater.sh
```

---

## 3. Rollback Safety

If an upstream update causes issues on the CardputerZero, every previous build is archived in:
```
~/.local/share/pokebonk/versions/<build_tag>/
```
You can instantly roll back to any previous version with a single command:
```bash
ln -sfn ~/.local/share/pokebonk/versions/v1.3.2 ~/.local/share/pokebonk/live
```
