/**
 * PokéBonk Zero — Offline Profile & Storage Persistence Adapter
 * Intercepts server API communications and stores unlocks, progress,
 * achievements, and match records directly to localStorage and JSON files.
 */

(() => {
  'use strict';

  console.log('[PokéBonk-Zero] Loading Local Sandbox Persistence Backend...');

  const STORAGE_KEY = 'pokebonk.profile.v1';
  const SETTINGS_KEY = 'pokebonk.settings.v1';

  // Default clean profile with all basic Kanto starters available
  function createDefaultProfile() {
    return {
      version: 1,
      name: 'Cardputer Pilot',
      stardust: 500,
      starter: 4, // Charmander
      seen: [1, 4, 7, 25],
      unlocked: [1, 4, 7, 25], // Bulbasaur, Charmander, Squirtle, Pikachu
      forms: [1, 4, 7, 25],
      shinies: [],
      classics: [],
      league: [1, 4, 7, 25],
      wins: {},
      counters: { runs: 0, wins: 0, kills: 0 },
      lab: { 'slot-move': 1, 'hp-boost': 1 },
      itemsOwned: ['soda-pop'],
      itemsOff: [],
      quests: {},
      runs: [],
      localSandbox: true
    };
  }

  // Load or initialize local profile
  function getProfile() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (e) {
      console.warn('Failed to parse local profile, re-initializing', e);
    }
    const def = createDefaultProfile();
    saveProfile(def);
    return def;
  }

  function saveProfile(profile) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
    } catch (e) {
      console.error('Failed to save profile to localStorage', e);
    }
  }

  // Inject backend bridge into global scope
  window.PB_LOCAL_BACKEND = {
    getProfile,
    saveProfile,
    recordRun(result) {
      const p = getProfile();
      p.counters.runs = (p.counters.runs || 0) + 1;
      p.counters.kills = (p.counters.kills || 0) + (result.kills || 0);
      if (result.victory) p.counters.wins = (p.counters.wins || 0) + 1;

      // Add to recent runs
      p.runs.unshift({
        id: `local-run-${Date.now()}`,
        date: Date.now(),
        kills: result.kills || 0,
        time: result.time || 0,
        victory: Boolean(result.victory)
      });
      p.runs = p.runs.slice(0, 30);
      saveProfile(p);
      console.log('[PokéBonk-Zero] Run saved locally:', result);
    }
  };
})();
