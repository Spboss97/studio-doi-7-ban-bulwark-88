// Avalon 19 story mode: game rules only (no DOM), so node can test them.
// Content comes from the staff packs (story19/packs/mapNN.json); this file only runs it.
(function (root) {
"use strict";
const TILE = 16, W = 40, H = 28, CAMP_W = 11, ARENA_X = 31;
const ROOMS = (typeof module !== "undefined" && module.exports) ? require("./room.js") : window.Avalon19Room, FEET = 6;   // the soles are 6 px under a body's centre
// What layer19.py found in each painting: "wet" and "bridge", one bit for every 2 x 2 pixels. Liquid is no ground; a bridge over it is.
// Maps made layer by layer (map19.py): the plan says where water, bridges and feet are, the pictures only follow it.
const MAPS = typeof window !== "undefined" ? window.AVALON19_MAPS || {} : (() => { const fs = require("fs"), at = process.env.DOI7_MAPS || require("path").join(__dirname, "..", "maps"), out = {}; try { for (const d of fs.readdirSync(at)) if (/^m\d{3}$/.test(d)) try { out[+d.slice(1)] = JSON.parse(fs.readFileSync(at + "/" + d + "/lop.json", "utf8")); } catch {} } catch {} return out; })();
const LOP = typeof window !== "undefined" ? window.AVALON19_LOP || {} : (() => { try { return JSON.parse(require("fs").readFileSync(process.env.DOI7_LOP || require("path").join(__dirname, "..", "bg", "lop", "lop.json"), "utf8")); } catch { return {}; } })();
const CELL = 2, bits = (s) => { if (!s) return null; const raw = atob(s), out = new Uint8Array(raw.length * 8); for (let i = 0; i < raw.length; i++) for (let b = 0; b < 8; b++) out[i * 8 + b] = (raw.charCodeAt(i) >> (7 - b)) & 1; return out; };
const FRAME_TOP = 4, FRAME_BOTTOM = 3;   // the scenery frame round the field (horizon above, parapet below), as in Avalon-17
const MECH = ["dash","shoot","volley","lob","trail","heal_allies","buff_allies","summon","explode","steal","front_shield","shell","drain","blink","pull","charm","reflect","revive","split","stealth","mark","combo","swarm","burrow"];
const DOT = { burn: 3, poison: 2, bleed: 2.5 };
const STATUS_TIME = { burn: 3, poison: 4, bleed: 3, slow: 2.5, root: 1.2, stun: 0.8, sleep: 2.5, blind: 3, confuse: 2.5, silence: 3, freeze: 1, knockback: 0 };

// rot.js (vendor/rot, BSD-3): cellular caves, digger rooms and simplex noise shape the obstacles
const ROT = root.ROT || (typeof require === "function" ? (() => { try { return require("../vendor/rot/rot.min.js"); } catch (e) { return null; } })() : null);
const LAYOUTS = ["grove", "boulders", "ruins", "canyon", "mixed"], DENSITY = { sparse: 0.7, normal: 1, dense: 1.3 };
// Chapter terrain: the ground, the big feature that changes how you cross the field, and the light.
// The staff pick them (pack.terrain); without a pick the chapter's own story words decide.
const GROUNDS = ["ashfield", "forestfloor", "mud", "minefloor", "flagstone", "riverbank", "courtyard", "snow", "basalt", "meadow"];
const FEATURES = ["cracks", "stream", "swamp", "rails", "graves", "river", "ramparts", "ice", "lava", "lake"];
const LIGHTS = ["dusk", "golden", "fog", "torch", "holy", "night", "grey", "cold", "ember", "silver"];
const STORY_TERRAIN = [
  [/\b(?:volcan|lava|obsidian|magma|ember)/i, ["basalt", "lava", "ember"]],
  [/\b(?:ice|snow|frozen|icefield|camlann)/i, ["snow", "ice", "cold"]],
  [/\b(?:marsh|swamp|bog|mist)/i, ["mud", "swamp", "fog"]],
  [/\b(?:mine|copper|tunnel|furnace|ore)/i, ["minefloor", "rails", "torch"]],
  [/\b(?:abbey|chapel|grave|bell|crypt)/i, ["flagstone", "graves", "holy"]],
  [/\b(?:ferry|dock|boat|river|harbou?r)/i, ["riverbank", "river", "night"]],
  [/\b(?:castle|armou?ry|rampart|fort|keep)/i, ["courtyard", "ramparts", "grey"]],
  [/\b(?:avalon|silver|mirror|isle)/i, ["meadow", "lake", "silver"]],
  [/\b(?:forest|oak|stag|grove|wood)/i, ["forestfloor", "stream", "golden"]],
  [/\b(?:ash|burnt|village|farm|mill)/i, ["ashfield", "cracks", "dusk"]],
];
function terrainOf(pack) {
  const t = pack.terrain || {};
  // the chapter's name speaks first, then its scenery, then its props
  let d = ["meadow", "stream", "golden"];
  for (const text of [(pack.en || pack).name, pack.scenery, (pack.props || []).join(" ")]) { const hit = STORY_TERRAIN.find(([re]) => re.test(text || "")); if (hit) { d = hit[1]; break; } }
  return { ground: GROUNDS.includes(t.ground) ? t.ground : d[0], feature: FEATURES.includes(t.feature) ? t.feature : d[1], light: LIGHTS.includes(t.light) ? t.light : d[2] };
}
const LIQUID = { lava: 1, river: 1, swamp: 1, lake: 1, stream: 1 };
function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function hash(str) { let h = 2166136261; for (const c of String(str)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

// 100 stages: chapter c (one staff pack) has ten stages. Stage 1 of a chapter is its story map
// (village, NPCs, quests), stages 2-9 are hunting grounds with 3-4 monster kinds each,
// stage 10 is the boss map. Stage numbers and difficulty follow Avalon-17's THE-GIOI.json.
const STAGES = 10;
const chapterOf = (s) => Math.ceil(s / STAGES), beatOf = (s) => ((s - 1) % STAGES) + 1;
const stageKind = (s) => (beatOf(s) === 1 ? "story" : beatOf(s) === STAGES ? "boss" : "hunt");
function huntKinds(beat) {   // fallback window of kinds (0-9, weakest first) when a pack has no monster list
  const from = beat - 2, size = beat % 2 ? 3 : 4;
  const out = []; for (let k = from; k < Math.min(10, from + size); k++) out.push(k);
  return out;
}
// Where each monster lives, read from its own name and skill; each hunting ground calls up the ones that fit it.
const HABITAT = {
  cave: /\b(?:bat|spider|worm|crawler|miner|mole|cave|crystal|web|burrow|tunnel|ant|dwarf|cart|foreman)/i,
  water: /\b(?:frog|leech|croc|crocodile|eel|fish|snake|serpent|drown|drowned|marsh|mosquito|crab|turtle|toad|water|tide|swamp|ferry|boat|ghoul|sailor|shark|angler|squid|siren|lighthouse|swan|lake|river|mud)/i,
  forest: /\b(?:wolf|boar|stag|bear|deer|owl|raven|crow|fox|treant|thorn|vine|wasp|bee|hound|bandit|hunter|wood|oak|mushroom|druid|sprite|tree|apple|scarecrow|dog|rat)/i,
  grave: /\b(?:ghost|skeleton|bone|corpse|wraith|spirit|zombie|ghoul|lich|grave|shade|banshee|soul|dead|lantern|crypt|nun|sin|shadow|legion)/i,
  ruins: /\b(?:knight|armou?r|soldier|banner|guard|statue|sentinel|archer|monk|bishop|legion|abbot|keeper|squire|angel|bell|priest|heretic|church|crossbowman|lancer|warhorse|mage|giant|traitor|rider|standard|mirror|raider|torchbearer|shieldbearer|leader|court|royal|gate)/i,
  fire: /\b(?:fire|lava|ember|cinder|flame|magma|salamander|drake|ash|imp|burn|burning|forge|coal|furnace|lizard|phoenix|dragon|cultist|obsidian|demon)/i,
  ice: /\b(?:ice|frost|frozen|snow|yeti|wight|cold|blizzard|winter|glacier|snowman|storm)/i,
  rock: /\b(?:boulder|golem|stone|rock|gargoyle|ore|copper|living|obsidian|iron)/i,
};
function habitatOf(m, en) {
  if (Array.isArray(m.habitat)) return m.habitat;
  const text = [(en || m).name, (en || m).skill].join(" ");
  return Object.keys(HABITAT).filter((h) => HABITAT[h].test(text));
}
const ZONE_OF_LAYOUT = { grove: ["forest"], boulders: ["cave", "rock"], ruins: ["ruins", "grave"], canyon: ["rock", "cave"], mixed: [] };
const ZONE_OF_FEATURE = { lava: ["fire"], cracks: ["fire"], ice: ["ice"], river: ["water"], swamp: ["water"], lake: ["water"], stream: ["water", "forest"], graves: ["grave"], rails: ["cave"], ramparts: ["ruins"] };
function zoneOf(layout, feature) { return [...new Set([...(ZONE_OF_LAYOUT[layout] || []), ...(ZONE_OF_FEATURE[feature] || [])])]; }
// 3-4 kinds that live in this ground, leaning stronger deeper into the chapter
function rosterTop(beat) { return Math.min(9, beat + (beat % 2 ? 0 : 1)); }   // the strongest kind climbs 3,3,5,5,7,7,9,9
function rosterFor(pack, beat, layout, feature, R) {
  const mons = pack.monsters || [], pick = (pack.roster || {})["s" + beat], top = rosterTop(beat);
  if (Array.isArray(pick) && pick.length >= 3 && pick.length <= 4 && pick.every((k) => mons[k]) && Math.max(...pick) === top) return pick.slice().sort((a, b) => a - b);
  if (mons.length < 10) return huntKinds(beat).filter((k) => mons[k]);
  const zone = zoneOf(layout, feature), n = beat % 2 ? 3 : 4, aim = top - 2;
  const score = [];
  for (let k = 0; k < top; k++) score.push({ k, v: habitatOf(mons[k], ((pack.en || {}).monsters || [])[k]).filter((h) => zone.includes(h)).length * 3 - Math.abs(k - aim) * 0.6 + R() * 0.4 });
  return [top, ...score.sort((a, b) => b.v - a.v).slice(0, n - 1).map((x) => x.k)].sort((a, b) => a - b);
}
// set pieces for the four corners of a boss map, read from the boss and the chapter
const LANDMARKS = ["bonfire", "great_tree", "ruined_house", "broken_tower", "standing_stones", "crystal_spire", "lava_vent", "shipwreck", "grave_cross", "war_banner", "dead_tree", "bone_pile"];
const BOSS_THEME = [
  [/\b(?:varro|avalon|throne of)/i, ["great_tree", "standing_stones", "broken_tower", "crystal_spire"]],
  [/\b(?:dragon|fire|lava|volcano|ember|ash phoenix)/i, ["lava_vent", "bone_pile", "lava_vent", "bonfire"]],
  [/\b(?:crystal|queen|ice|frost|snow|camlann)/i, ["crystal_spire", "war_banner", "crystal_spire", "bone_pile"]],
  [/\b(?:ferry|ferryman|river|boat|sailor|siren)/i, ["shipwreck", "dead_tree", "shipwreck", "bonfire"]],
  [/\b(?:abbot|heretic|priest|monk|abbey|nun)/i, ["grave_cross", "broken_tower", "grave_cross", "bonfire"]],
  [/\b(?:golem|mine|copper|siege|stone)/i, ["crystal_spire", "broken_tower", "standing_stones", "bonfire"]],
  [/\b(?:serpent|snake|marsh|swamp|mist)/i, ["dead_tree", "bone_pile", "dead_tree", "standing_stones"]],
  [/\b(?:stag|antler|forest|druid|wolf|bear)/i, ["great_tree", "standing_stones", "great_tree", "bonfire"]],
  [/\b(?:knight|shield|castle|king)/i, ["broken_tower", "war_banner", "ruined_house", "war_banner"]],
  [/\b(?:crow|captain|village|raider|bandit)/i, ["ruined_house", "bonfire", "war_banner", "ruined_house"]],
];
const FEATURE_THEME = { lava: "lava_vent", ice: "crystal_spire", river: "shipwreck", lake: "great_tree", swamp: "dead_tree", stream: "great_tree", graves: "grave_cross", ramparts: "broken_tower", rails: "crystal_spire", cracks: "ruined_house" };
function bossCorners(pack, terrain) {
  const pick = pack.bossCorners;
  if (Array.isArray(pick) && pick.length === 4 && pick.every((k) => LANDMARKS.includes(k))) return pick.slice();
  const src = pack.en || pack, text = [typeof src.boss === "string" ? src.boss : (src.boss || {}).name, src.name].join(" ");
  for (const [re, set] of BOSS_THEME) if (re.test(text)) return set.slice();
  const f = FEATURE_THEME[(terrain || {}).feature] || "standing_stones";
  return [f, "bonfire", f, "broken_tower"];
}
// 10-20 monsters a map: hunting grounds climb one by one through the chapter, and chapter by chapter
function mobCount(kind, chapter, beat) {
  const start = 10 + Math.round(((chapter - 1) * 3) / 9);
  if (kind === "hunt") return Math.min(20, start + (beat - 2));
  if (kind === "boss") return Math.min(15, 10 + Math.floor(chapter / 2));
  return start;
}
function newGame(packs, save, world) {
  const g = { packs, world: world || null, mapIndex: 0, gold: 20, chest: { gold: 0, potions: 0 }, potions: 1, weapon: 1, level: 1, xp: 0,
    cleared: [], unlocked: 1, log: [], stages: 2 };
  if (save) {
    Object.assign(g, save);
    if (save.stages !== 2) {   // saves from the 10-map version counted chapters
      const ch = save.cleared || [];
      g.cleared = []; for (const c of ch) for (let b = 1; b <= STAGES; b++) g.cleared.push((c - 1) * STAGES + b);
      g.unlocked = ((save.unlocked || 1) - 1) * STAGES + 1; g.stages = 2;
    }
  }
  return g;
}
function playerStats(g) {
  const hpMax = 90 + g.level * 12;
  return { hpMax, attack: 8 + g.weapon * 6 + g.level * 2, speed: 78 };
}
// The staff's boss HP plus stamina: by each boss the player has a stronger weapon and level, and a fight must last long enough to show every phase.
function bossHP(pack) { return ((pack.stats || {}).bossHP || 280) + 1500 + 700 * (pack.map - 1); }
function smithCost(g) { return 30 * g.weapon * g.weapon; }
const POTION_COST = 15;

// One stage from one staff pack.
function stageStats(g, pack, stage) {
  const st = pack.stats || {}, lv = st.level || [1, 5], beat = beatOf(stage), wd = g.world && g.world[stage - 1];
  const level = lv[0] + Math.round(((beat - 1) * (lv[1] - lv[0])) / (STAGES - 1));
  return { ...st, level: [level, Math.min(lv[1] + 1, level + 1)], hp: wd ? wd.hp : (st.hp || 26) * (1 + 0.04 * (beat - 1)),
    damage: wd ? wd.damage : (st.damage || 5) * (1 + 0.03 * (beat - 1)), speed: wd ? wd.speed : st.speed || 42, seed: wd ? wd.seed : hash(pack.name) ^ stage * 7919 };
}
const ROCKY = /rock|stone|cairn|obsidian|ore|rubble|crystal|snow|bone|skull|ice|statue|grave|barrel|crate/, WALLY = /wall|fence|rail|beam|bridge|dock|rope|banner|rack/, TREEY = /tree|oak|willow|yew|ash|apple|fern|reed|flower|mushroom|stump|log|haystack/;
function obstacleKinds(pack) {
  const pool = (pack.obstacles || []).concat(pack.props || []).filter(Boolean);
  const pick = (re, d) => { const k = pool.filter((x) => re.test(x)); return k.length ? k : [d]; };
  return { rock: pick(ROCKY, "rock"), wall: pick(WALLY, "wall"), tree: pick(TREEY, "tree") };
}
function buildMap(g, pack, stage) {
  stage = stage || (pack.map - 1) * STAGES + 1;
  const kind = stageKind(stage), beat = beatOf(stage), st = stageStats(g, pack, stage), R = rng(st.seed);
  const solid = new Uint8Array(W * H), keep = new Uint8Array(W * H);
  for (let x = 0; x < W; x++) { solid[x] = 1; solid[(H - 1) * W + x] = 1; }
  for (let y = 0; y < H; y++) { solid[y * W] = 1; solid[y * W + W - 1] = 1; }
  for (let y = 0; y < H; y++) if (y < FRAME_TOP || y >= H - FRAME_BOTTOM) for (let x = 0; x < W; x++) solid[y * W + x] = 1;
  // exit on the right wall: opens after the hunt (story, hunt); the boss map has no exit
  const gate = kind === "boss" ? { x: -1, y0: 0, y1: -1, open: true } : { x: W - 1, y0: 12, y1: 15, open: false };
  for (let y = gate.y0; y <= gate.y1; y++) solid[y * W + gate.x] = 0;
  const startX = kind === "story" ? 6 : 2;
  // a winding road from the start to the exit stays clear, so every stage can be crossed
  let ry = 13, rx = startX;
  while (rx < W - 1) {
    for (let dy = -1; dy <= 1; dy++) keep[(ry + dy) * W + rx] = 1;
    if (R() < 0.35) { const ny = clamp(ry + (R() < 0.5 ? -1 : 1), FRAME_TOP + 1, H - FRAME_BOTTOM - 2); for (let dy = -1; dy <= 1; dy++) keep[(ny + dy) * W + rx] = 1; ry = ny; } else rx++;
  }
  // the road may end far above or below the exit: the last columns join them
  for (let y = Math.min(12, ry - 1); y <= Math.max(15, ry + 1); y++) for (let x = W - 4; x < W; x++) keep[y * W + x] = 1;
  const campW = kind === "story" ? CAMP_W : 3;
  for (let y = 1; y < H - 1; y++) for (let x = 1; x <= campW; x++) if (kind === "story" ? y > 4 && y < H - 4 : true) keep[y * W + x] = 1;
  if (kind === "boss") for (let y = 8; y <= 19; y++) for (let x = 29; x <= 38; x++) keep[y * W + x] = 1;   // the boss's clearing
  // what the picture shows as house, tree, water or wall is closed: nothing walks, stands or grows there
  const made = MAPS[stage], lop = made || LOP[stage] || {}, room = made ? made.room : ROOMS[stage] || { L: 1, T: FRAME_TOP, R: 1, B: H - FRAME_BOTTOM, cutL: 0, cutR: 0, boxes: [] }, camp = kind === "story" ? CAMP_W + 1 : 0, shut = new Uint8Array(W * H), thin = new Uint8Array(W * H), open = new Uint8Array(W * H);
  const painted = !!(made || ROOMS[stage]);   // a painted map is complete: what stands in the way is what the picture shows, nothing is strewn, flooded or built over it
  const walls = [[0, 0, W, room.T], [0, room.B, W, H], [0, 0, room.L, H], [W - room.R, 0, W, H], ...room.boxes];
  const way = (x, y) => y >= 12 && y <= 15 && ((!camp && x < Math.max(3, room.cutL)) || (gate.x > 0 && x >= W - Math.max(2, room.cutR)));   // the way in and the way out
  const water = bits(lop.wet), bridge = bits(lop.bridge), soft = new Uint8Array(W * H), CW = W * TILE / CELL, N = TILE / CELL;   // soft: closed for building and planning because some of it is liquid; a body is stopped at the very edge
  const share = (a, x, y) => { let n = 0; if (a) for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) n += a[(y * N + j) * CW + x * N + i]; return n / N / N; };
  if (bridge) for (let i = 0; i < bridge.length; i++) if (bridge[i]) { const x = (i % CW) / N, y = Math.floor(i / CW) / N; if (x < room.L || y < room.T || x >= W - room.R || y >= room.B) bridge[i] = 0; }   // the far piers of the scenery lead nowhere
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (way(x, y)) open[y * W + x] = 1;
    if (share(bridge, x, y) > 0) keep[y * W + x] = 1;   // nothing is put down on a bridge
    if (share(bridge, x, y) > 0.7) continue;
    const part = !way(x, y) && walls.some(([a, b, c, d]) => Math.max(0, Math.min(x + 1, c) - Math.max(x, a)) * Math.max(0, Math.min(y + 1, d) - Math.max(y, b)) >= (x < camp ? 0.3 : painted ? 0.12 : 0.5));
    if (!part && share(water, x, y) > 0.02) { soft[y * W + x] = shut[y * W + x] = 1; if (x >= camp) { solid[y * W + x] = 1; keep[y * W + x] = 0; } }
    if (part) { shut[y * W + x] = 1; if (painted) thin[y * W + x] = 1; if (x >= camp) { solid[y * W + x] = 1; keep[y * W + x] = 0; } }
  }
  // the road again where the picture cut it: the shortest way round, three tiles wide where there is room
  const span = [], end = kind === "boss" ? 13 * W + ARENA_X : 13 * W + W - 1, route = (over) => {
    const from = new Int32Array(W * H).fill(-1), q = [startX + 13 * W]; from[q[0]] = q[0];
    for (let i = 0; i < q.length && from[end] < 0; i++) for (const s of [1, -1, W, -W]) { const k = q[i] + s; if (k < 0 || k >= W * H || (s * s === 1 && Math.floor(k / W) !== Math.floor(q[i] / W)) || from[k] >= 0 || (!(over && soft[k]) && ((solid[k] && k % W !== gate.x) || shut[k]))) continue; from[k] = q[i]; q.push(k); }
    const path = []; for (let k = end; from[k] >= 0; k = from[k]) { path.push(k); if (from[k] === k) break; }
    return path;
  };
  const plank = (k) => {   // boards over the liquid of one tile
    if (!soft[k]) return; const x = k % W, y = Math.floor(k / W); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) water[(y * N + j) * CW + x * N + i] = 0;
    soft[k] = shut[k] = solid[k] = 0; keep[k] = 1; span.push(k);
  };
  if (water) for (let x = startX - 1; x <= startX + 1; x++) for (const y of [13, 14]) plank(y * W + x);   // nobody starts in the water
  if (water && gate.x > 0) for (let x = W - Math.max(2, room.cutR); x < W; x++) for (const y of [13, 14]) plank(y * W + x);   // the middle of the way out is never a puddle
  if (water && !route(false).length) for (const k of route(true)) for (const s of [0, W]) plank(k + s);   // a stream cuts the way through: two tiles wide
  for (const k of route(false)) for (const s of [0, 1, -1, W, -W]) if (!solid[k + s]) keep[k + s] = 1;
  // the chapter's terrain feature (lava rivers, a black river, swamp pools...) grows deeper into the chapter
  const terrain = terrainOf(pack), feat = new Uint8Array(W * H);   // 1 liquid (blocks), 2 bridge, 3 surface mark
  for (const k of span) feat[k] = 2;
  const FR = rng((st.seed || 1) ^ 0x9e3779b9), fx0 = kind === "story" ? CAMP_W + 2 : 4;
  const wet = (x, y, v) => { if (x < 1 || y < FRAME_TOP || x >= W - 1 || y >= H - FRAME_BOTTOM || x < fx0) return; const i = y * W + x; if (v === 1 && keep[i]) { feat[i] = 2; return; } if (!feat[i] || v === 1) feat[i] = v; };
  const deep = kind === "boss" ? 1.4 : 0.55 + beat * 0.09;
  const band = (width) => {   // a meandering band from top to bottom
    let cx = fx0 + 3 + Math.floor(FR() * (W - fx0 - 8)), ph = FR() * 6.3;
    for (let y = 1; y < H - 1; y++) { cx += Math.round(Math.sin(y / 3 + ph) * 0.9 + (FR() - 0.5)); cx = clamp(cx, fx0 + 1, W - 4); for (let k = 0; k < width; k++) wet(cx + k, y, 1); }
  };
  const blobs = (n, r, v) => { for (let i = 0; i < n; i++) { const bx = fx0 + 2 + Math.floor(FR() * (W - fx0 - 5)), by = 3 + Math.floor(FR() * (H - 6)), rr = r * (0.6 + FR() * 0.8); for (let y = -3; y <= 3; y++) for (let x = -4; x <= 4; x++) if ((x * x) / (rr * rr * 1.6) + (y * y) / (rr * rr) < 1 + FR() * 0.3) wet(bx + x, by + y, v); } };
  const f = terrain.feature;
  if (!painted && (kind !== "story" || f === "rails" || f === "graves" || f === "cracks")) {
    if (f === "lava") { for (let i = 0, n = Math.round(deep * 1.6); i < n; i++) band(2 + (i === 0 && beat > 6 ? 1 : 0)); blobs(Math.round(deep * 3), 2.2, 1); }
    else if (f === "river") { band(3); if (deep > 1) band(2); }
    else if (f === "stream") { band(1); if (deep > 0.9) band(1); }
    else if (f === "swamp" || f === "lake") blobs(Math.round(deep * (f === "lake" ? 3 : 6)), f === "lake" ? 3.2 : 2, 1);
    else if (f === "ice") blobs(Math.round(deep * 6), 3, 3);
    else if (f === "cracks") blobs(Math.round(deep * 7), 1.4, 3);
    else if (f === "rails") for (let x = fx0; x < W - 1; x++) for (let y = 1; y < H - 1; y++) if (keep[y * W + x] && !keep[(y - 1) * W + x]) wet(x, y, 3);
    else if (f === "graves" || f === "ramparts") blobs(Math.round(deep * 4), 2.5, 3);
  }
  if (!painted && kind === "boss" && LIQUID[f]) for (let a = 0; a < 6.28; a += 0.05) wet(Math.round(33.5 + Math.cos(a) * 7), Math.round(13.5 + Math.sin(a) * 7.5), 1);   // a moat round the boss
  for (let i = 0; i < W * H; i++) if (feat[i] === 1) solid[i] = 1;
  const props = [], kinds = obstacleKinds(pack), deco = (pack.props || []).filter(Boolean);
  const put = (x, y, k) => { if (painted || x < 1 || y < 1 || x >= W - 1 || y >= H - 1 || solid[y * W + x] || shut[y * W + x] || keep[y * W + x]) return false; solid[y * W + x] = 1; props.push({ kind: k, x, y }); return true; };
  const any = (list) => list[Math.floor(R() * list.length)];
  // the layout the staff chose for this stage (pack.layout s2..s9), shaped with rot.js
  const layout = (pack.layout || {})["s" + beat] || (kind === "hunt" ? LAYOUTS[(beat + pack.map) % 4] : "mixed");
  const dens = DENSITY[(pack.density || {})["s" + beat]] || 1, x0 = campW + 2, x1 = W - 3;
  const inField = (x, y) => x >= x0 && x <= x1 && y >= FRAME_TOP && y < H - FRAME_BOTTOM;
  let shaped = false;
  if (ROT && layout !== "mixed") {
    ROT.RNG.setSeed(st.seed || 1); shaped = true;
    if (layout === "grove") {
      const nz = new ROT.Noise.Simplex(), cut = 0.62 - 0.22 * dens;
      for (let y = 2; y < H - 2; y++) for (let x = x0; x <= x1; x++) {
        const v = nz.get(x / 6, y / 6) * 0.75 + nz.get(x / 2.5, y / 2.5) * 0.25;
        if (v > cut) put(x, y, any(kinds.tree)); else if (v < -0.8 && R() < 0.4) put(x, y, any(kinds.rock));
      }
    } else if (layout === "boulders" || layout === "canyon") {
      const cel = new ROT.Map.Cellular(W, H, { born: [5, 6, 7, 8], survive: [4, 5, 6, 7, 8] });
      cel.randomize(layout === "canyon" ? 0.3 : 0.36 + 0.06 * dens);
      if (layout === "canyon") for (let x = 0; x < W; x++) for (let y = 0; y < H; y++) if ((y < 7 || y > H - 8) && ROT.RNG.getUniform() < 0.55 + 0.15 * dens) cel.set(x, y, 1);
      for (let i = 0; i < 3; i++) cel.create();
      cel.create((x, y, v) => { if (v && inField(x, y)) put(x, y, layout === "canyon" && (y < 4 || y > H - 5) && R() < 0.3 ? any(kinds.tree) : any(kinds.rock)); });
    } else if (layout === "ruins") {
      const dig = new ROT.Map.Digger(W - x0 - 2, H - 4, { roomWidth: [4, 8], roomHeight: [3, 6], dugPercentage: 0.3 + 0.12 * dens });
      dig.create();
      for (const room of dig.getRooms()) {
        const L = room.getLeft() + x0 - 1, Rt = room.getRight() + x0 + 1, T0 = room.getTop() + 1, B = room.getBottom() + 3;
        for (let x = L; x <= Rt; x++) for (const y of [T0, B]) if (R() > 0.22) put(x, y, any(kinds.wall));
        for (let y = T0; y <= B; y++) for (const x of [L, Rt]) if (R() > 0.22) put(x, y, any(kinds.wall));
        if (R() < 0.6) put(Math.round((L + Rt) / 2), Math.round((T0 + B) / 2), any(kinds.rock));
      }
      for (let i = 0; i < 6 * dens; i++) put(x0 + Math.floor(R() * (x1 - x0)), 2 + Math.floor(R() * (H - 4)), any(kinds.tree));
    }
  }
  // every stage still carries all three: boulders, walls and trees (the old mixed field when no layout was chosen)
  const extra = shaped ? 0.45 : 1;
  for (let i = 0, n = Math.round((5 + (beat % 4)) * extra * dens); i < n; i++) {
    const cx = campW + 3 + Math.floor(R() * (W - campW - 7)), cy = 3 + Math.floor(R() * (H - 6)), k = any(kinds.rock);
    for (let j = 0, m = 2 + Math.floor(R() * 4); j < m; j++) put(cx + Math.floor(R() * 3) - 1, cy + Math.floor(R() * 3) - 1, k);
  }
  for (let i = 0, n = Math.max(1, Math.round((2 + (beat % 3)) * extra * dens)); i < n; i++) {
    const vert = R() < 0.6, len = 4 + Math.floor(R() * 6), x0w = campW + 4 + Math.floor(R() * (W - campW - 9)), y0 = 2 + Math.floor(R() * (H - 4 - (vert ? len : 0))), k = any(kinds.wall);
    for (let j = 0; j < len; j++) if (R() > 0.12) put(x0w + (vert ? 0 : j), y0 + (vert ? j : 0), k);
  }
  for (let i = 0, n = Math.max(1, Math.round((4 + (beat % 3)) * extra * dens)); i < n; i++) {
    const cx = 2 + Math.floor(R() * (W - 4)), cy = 2 + Math.floor(R() * (H - 4)), k = any(kinds.tree);
    for (let j = 0, m = 3 + Math.floor(R() * 5); j < m; j++) put(cx + Math.floor(R() * 5) - 2, cy + Math.floor(R() * 5) - 2, k);
  }
  // the chosen scenery props around the edges and in the camp's corners
  for (let i = 0, tries = 0; deco.length && i < 18 && tries < 600; tries++) {
    const x = 1 + Math.floor(R() * (W - 2)), y = 1 + Math.floor(R() * (H - 2));
    if (y > FRAME_TOP + 1 && y < H - FRAME_BOTTOM - 2 && x > 3 && x < W - 4 && R() < 0.7) continue;
    if (put(x, y, deco[i % deco.length])) i++;
  }
  // a crowded field can refuse the one wall it was offered: every group gets a few pieces, on free ground or in place of the commonest one
  const groupOf = (p) => Object.keys(kinds).find((g) => kinds[g].includes(p.kind)), count = (g) => props.filter((p) => groupOf(p) === g).length;
  for (const g of ["rock", "wall", "tree"]) {
    for (let t = 0; count(g) < 4 && t < 200; t++) {
      const x = x0 + Math.floor(R() * (x1 - x0 - 2)), y = FRAME_TOP + Math.floor(R() * (H - FRAME_TOP - FRAME_BOTTOM)), k = any(kinds[g]);
      for (let j = 0; j < 3; j++) put(x + j, y, k);
    }
    if (count(g) < 4) {
      const most = ["rock", "wall", "tree"].sort((a, b) => count(b) - count(a))[0], spare = props.filter((p) => groupOf(p) === most && inField(p.x, p.y));
      if (spare.length > 12) { const i = Math.floor(R() * (spare.length - 5)), k = any(kinds[g]); for (const p of spare.slice(i, i + 5)) p.kind = k; }
    }
  }
  for (let t = 0; props.length < 44 && t < 400; t++) put(x0 + Math.floor(R() * (x1 - x0)), FRAME_TOP + Math.floor(R() * (H - FRAME_TOP - FRAME_BOTTOM)), any(kinds[["rock", "tree", "wall"][t % 3]]));
  const c = (tx, ty) => ({ x: (tx + 0.5) * TILE, y: (ty + 0.5) * TILE });
  const npcs = [], spots = (made && made.people) || SPOTS[pack.map] || SPOTS[2], at = (i) => spot(spots[i]);
  if (kind === "story") {
    npcs.push({ id: "lead", name: pack.lead, ...at(0), lines: lead(pack), hurt: pack.map === 1 },
      { id: "chest", name: "Rương kho đồ", ...at(1), sign: (pack.signs || {}).chest || "chest", service: "chest" },
      { id: "market", name: "Chợ", ...at(2), sign: (pack.signs || {}).market || "coin", service: "market" },
      { id: "smith", name: "Thợ rèn", ...at(3), sign: (pack.signs || {}).smith || "anvil", service: "smith" });
    const folk = pack.folk ? [pack.folk.v1, pack.folk.v2, pack.folk.v3] : [];
    folk.forEach((line, i) => npcs.push({ id: "folk" + i, name: "Dân " + (i + 1), ...at(4 + i), lines: [line] }));
  }
  // tiles Cai can reach from the start; closed pockets left by the layout get no monsters
  const reach = new Uint8Array(W * H), q = [startX + 13 * W]; reach[q[0]] = 1;
  while (q.length) { const i = q.pop(), x = i % W, y = (i / W) | 0; for (const j of [i - 1, i + 1, i - W, i + W]) { const jx = j % W; if (j < 0 || j >= W * H || Math.abs(jx - x) > 1 || reach[j] || solid[j]) continue; reach[j] = 1; q.push(j); } }
  const sp = { ...pack, stats: st }, mobs = [], monsters = pack.monsters || [];
  // boss maps: four landmarks tied to the boss stand in the four corners
  const corners = kind === "boss" && !painted ? bossCorners(pack, terrain) : [];
  corners.forEach((k, i) => {
    const cy0 = i < 2 ? FRAME_TOP : H - FRAME_BOTTOM - 3, free = (x0) => { for (let y = cy0; y < cy0 + 3; y++) for (let x = x0; x < x0 + 3; x++) if (keep[y * W + x]) return false; return true; };
    const cx0 = (i % 2 ? [W - 7, W - 10, W - 13, W - 16] : [4, 7, 10, 13]).find(free) ?? (i % 2 ? W - 7 : 4);
    for (let y = cy0; y < cy0 + 3; y++) for (let x = cx0; x < cx0 + 3; x++) { const j = y * W + x; if (keep[j]) continue; solid[j] = 1; feat[j] = 0; }
    for (let n = props.length - 1; n >= 0; n--) { const q = props[n]; if (q.x >= cx0 - 1 && q.x <= cx0 + 3 && q.y >= cy0 - 1 && q.y <= cy0 + 3) { props.splice(n, 1); if (q.x < cx0 || q.x > cx0 + 2 || q.y < cy0 || q.y > cy0 + 2) solid[q.y * W + q.x] = 0; } }   // no picture, no wall
    corners[i] = { kind: k, x: cx0 + 1, y: cy0 + 1 };
  });
  const zone = zoneOf(layout, terrain.feature);
  const fit = (list, n) => list.map((k) => ({ k, v: habitatOf(monsters[k] || {}, ((pack.en || {}).monsters || [])[k]).filter((h) => zone.includes(h)).length })).sort((a, b) => b.v - a.v || b.k - a.k).slice(0, n).map((x) => x.k);
  const types = (kind === "story" ? [0, 1, 2].filter((k) => monsters[k]).slice(0, 2) : kind === "boss" ? fit([6, 7, 8, 9].filter((k) => monsters[k]), 2) : rosterFor(pack, beat, layout, terrain.feature, R)).filter((k) => monsters[k]);
  const total = mobCount(kind, pack.map, beat);
  for (let t = 0; t < types.length; t++) {
    const k = types[t], m = monsters[k];
    const each = Math.floor(total / types.length) + (t < total % types.length ? 1 : 0);
    for (let j = 0; j < each; j++) {
      let x, y, n = 0;
      do { x = campW + 3 + Math.floor(R() * (W - campW - 5)); y = FRAME_TOP + 1 + Math.floor(R() * (H - FRAME_TOP - FRAME_BOTTOM - 2)); } while ((solid[y * W + x] || !reach[y * W + x] || (kind === "boss" && x > 28)) && n++ < 200);
      mobs.push(spawnMob(sp, m, k, c(x, y), R));
    }
  }
  const target = kind === "story" ? Math.min(8, mobs.length) : kind === "hunt" ? Math.ceil(mobs.length * 0.75) : 0;
  const bd = pack.bossDesign || {}, bstats = pack.stats || {};
  const boss = { boss: true, name: pack.boss, ...c(34, 13), hp: bossHP(pack), hpMax: bossHP(pack), phase: 1,
    phases: +bd.phases || 2, second: (+bd.second || 50) / 100, ultimate: bd.ultimate || null, cd: 3, speed: (st.speed || 42) * 0.8,
    damage: (st.damage || 5) * 2, status: [], level: 10, vx: 0, vy: 0, statuses: {}, flags: {}, mechs: monsters.map((m) => [].concat(m.mechanic || [])).filter((x) => x.length), alive: kind === "boss", t: 0 };
  return { pack, stage, beat, kind, layout, terrain, feat, corners, target, startX, room, painted, shut, soft, thin, open, wet: water, bridge, slow: bits(lop.slow), made, walls: camp || painted ? walls : [], start: kind === "story" && spots[7] ? spot(spots[7]) : null, solid, keep, props, npcs, mobs, boss, gate, kills: 0, fx: [], shots: [], hazards: [], talked: {}, visited: {}, done: false, legendSeen: false };
}
function lead(pack) { const l = pack.lead_lines || {}; return [l.l1, l.l2, l.l3].filter(Boolean); }
function spawnMob(pack, m, k, at, R) {
  const st = pack.stats || {}, lv = st.level || [1, 5];
  const level = lv[0] + Math.floor(R() * (lv[1] - lv[0] + 1));
  const grow = 1 + 0.06 * k;   // later monsters of a map hit a little harder
  return { id: m.id, name: m.name, skill: m.skill, mech: [].concat(m.mechanic || []), status: [].concat(m.status || []).filter((x) => x !== "none"), fxName: m.fx, kind: k, level,
    x: at.x, y: at.y, home: { x: at.x, y: at.y }, hp: Math.round((st.hp || 26) * grow), hpMax: Math.round((st.hp || 26) * grow),
    damage: (st.damage || 5) * grow, speed: (st.speed || 42) * (m.mechanic === "swarm" ? 1.4 : 1), cd: (st.cooldown || 6) * (0.4 + R() * 0.6),
    cdMax: st.cooldown || 6, hit: 0, alive: true, statuses: {}, flags: {}, vx: 0, vy: 0 };
}

function newPlayer(g, map) {
  const s = playerStats(g);
  return { x: ((map && map.startX) || 6) * TILE + TILE / 2, y: 13.5 * TILE, ...(map && map.start), hp: s.hpMax, hpMax: s.hpMax, face: { x: 1, y: 0 }, swing: 0, dash: 0, dashCd: 0,
    statuses: {}, marked: false, inv: 0, dead: false };
}

function blocked(map, x, y, flies) {
  const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
  if (tx < 0 || ty < 0 || tx >= W || ty >= H) return true;
  if (tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1) return !map.gate.open;
  const cell = Math.floor(y / CELL) * (W * TILE / CELL) + Math.floor(x / CELL);
  if (map.bridge && map.bridge[cell]) return false;
  if (map.wet && map.wet[cell]) return !flies;   // a bolt crosses the water, a body does not
  const at = ty * W + tx;
  if (map.solid[at] && !map.soft[at] && !map.thin[at]) return true;
  if ((map.painted || x < (CAMP_W + 1) * TILE) && !map.open[at]) for (const [a, c, d, e, low] of map.walls) if (!(low && flies) && x > a * TILE && x < d * TILE && y > c * TILE && y < e * TILE) return true;   // to the pixel, as the thing is painted
  return false;
}
const WADE = 0.6, wades = (map, b) => !!map.slow && !!map.slow[Math.floor((b.y + FEET) / CELL) * (W * TILE / CELL) + Math.floor(b.x / CELL)];   // through a puddle one goes slowly
// A body is as wide as its feet and stands on them; a single point let half of it sink into trees and walls.
const hits = (map, x, y, half) => blocked(map, x - half, y + 1) || blocked(map, x + half, y + 1) || blocked(map, x - half, y + FEET) || blocked(map, x + half, y + FEET) || blocked(map, x, y + 1) || blocked(map, x, y + FEET);
function moveBody(map, b, dx, dy) {
  const half = b.statuses ? 5 : 3, bad = hits(map, b.x, b.y, half) ? (x, y) => blocked(map, x, y) : (x, y) => hits(map, x, y, half);   // pushed into something: it may still walk out
  const slide = (x, y, d) => { for (let n = 1; n <= 6; n++) for (const s of [n, -n]) if (!bad(x ? b.x + x : b.x + s, y ? b.y + y : b.y + s)) return Math.sign(s) * Math.min(Math.abs(d), n); return 0; };   // round a corner instead of catching on it
  if (dx) { if (!bad(b.x + dx, b.y)) b.x += dx; else if (Math.abs(dy) < Math.abs(dx) * 0.3) { const s = slide(dx, 0, dx); if (s && !bad(b.x, b.y + s)) b.y += s; } }
  if (dy) { if (!bad(b.x, b.y + dy)) b.y += dy; else if (Math.abs(dx) < Math.abs(dy) * 0.3) { const s = slide(0, dy, dy); if (s && !bad(b.x + s, b.y)) b.x += s; } }
}
function fx(map, name, x, y, extra) { if (name) map.fx.push({ name, x, y, t: 0, ...extra }); }

function applyStatus(p, s, src) {
  if (!s || s === "none") return;
  if (s === "knockback") {
    const d = Math.max(1, dist(p, src)); p.kx = ((p.x - src.x) / d) * 160; p.ky = ((p.y - src.y) / d) * 160; return;
  }
  if (HOLDS.includes(s) && (p.free > 0 || HOLDS.some((h) => p.statuses[h]))) return;   // one hold at a time, and a breath after it
  p.statuses[s] = STATUS_TIME[s] || 2;
}
const HOLDS = ["root", "stun", "sleep", "freeze"], FREE = 1.2;
// The way round obstacles: steps to Cai from every tile, made again when he enters another tile.
function wayTo(map, o, p) {
  const at = Math.floor(p.y / TILE) * W + Math.floor(p.x / TILE);
  if (!map.way || map.way.at !== at) {
    const f = new Int16Array(W * H).fill(-1), q = [at]; f[at] = 0;
    for (let i = 0; i < q.length; i++) for (const s of [1, -1, W, -W]) { const k = q[i] + s; if (k < 0 || k >= W * H || f[k] >= 0 || map.solid[k] || k % W === map.gate.x) continue; f[k] = f[q[i]] + 1; q.push(k); }
    map.way = { at, f };
  }
  const f = map.way.f, x = Math.floor(o.x / TILE), y = Math.floor(o.y / TILE), here = f[y * W + x], n = Math.ceil(dist(o, p) / 6);
  let clear = true; for (let i = 1; i < n && clear; i++) clear = !blocked(map, o.x + ((p.x - o.x) * i) / n, o.y + ((p.y - o.y) * i) / n);
  if (clear || here <= 1) return p;
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (f[(y + dy) * W + x + dx] === here - 1) return { x: (x + dx + 0.5) * TILE, y: (y + dy + 0.5) * TILE };
  return p;
}
// Where the camp's people stand, one row for each chapter: the feet, in tiles, read off that village's own painting, so that nobody stands on a well,
// a tent or a tree. Order: lead, chest, market, smith, three villagers, and Cai's own start where the usual one is taken.
const SPOTS = {
  1: [[9.4, 14.1], [7.1, 18.1], [10.3, 12.4], [11.6, 15.2], [7.2, 20.4], [10.3, 18.9], [9.4, 22]],
  2: [[9.3, 11.4], [5, 13.1], [9.7, 9.1], [11.6, 11.8], [5.4, 17.2], [8.6, 16.4], [10.6, 19]],
  3: [[6, 10.8], [4, 11.35], [9.8, 11.2], [11.4, 12.2], [5.5, 15.7], [5.2, 18], [7.6, 20.2]],
  4: [[8.6, 16.1], [6.5, 21.2], [6.7, 17.3], [10.6, 15.5], [11.6, 17.1], [8.7, 19], [9.9, 17.6]],
  5: [[7.4, 12.3], [4, 14.4], [11.5, 12.1], [7.9, 19.2], [10.3, 15.2], [11.2, 17.8], [9.9, 19.2]],
  6: [[7.4, 10.5], [9.6, 11.1], [11.4, 9.3], [5.2, 12], [8.8, 15.3], [5.6, 17.3], [10.2, 18.7]],
  7: [[7.9, 11.2], [4.6, 13.2], [9.6, 9.2], [11.2, 11.5], [5.2, 16.8], [8.6, 16], [10.2, 19.4]],
  8: [[5.6, 9.9], [11.6, 10.6], [3.4, 13], [10.2, 13.1], [4.2, 16.8], [8.2, 16.2], [9.8, 19.4]],
  9: [[6.9, 11.6], [4.8, 12.4], [9.5, 10.2], [8.9, 12.2], [4.9, 16.6], [8.1, 16.2], [10.2, 19.2]],
  10: [[9.4, 15.4], [10.9, 12.7], [4.7, 16.7], [10.9, 17.1], [4.9, 20], [7.8, 19.6], [9.8, 20.8], [7.2, 16.6]],
};
const spot = ([x, y]) => ({ x: x * TILE, y: y * TILE - FEET });
const inCamp = (map, o) => map.kind === "story" && o.x < (CAMP_W + 1) * TILE;   // the village camp is a safe place
function hurtPlayer(world, dmg, src) {
  const p = world.player;
  if (p.inv > 0 || p.dead || inCamp(world.map, p)) return 0;
  let d = dmg * (p.marked ? 2 : 1); p.marked = false;
  if (p.statuses.sleep) delete p.statuses.sleep;
  p.hp -= d; p.inv = 0.45; p.flinch = 0.2;
  if (src && src.status) for (const s of src.status) if (Math.random() < 0.5 || world.sure) applyStatus(p, s, src);
  if (p.hp <= 0) { p.hp = 0; p.dead = true; }
  return d;
}

// Each mechanic is a skill the monster casts when its cooldown is ready and Cai is near.
const SKILLS = {
  dash(w, m, p) { const d = Math.max(1, dist(m, p)); m.vx = ((p.x - m.x) / d) * m.speed * 5; m.vy = ((p.y - m.y) / d) * m.speed * 5; m.dashT = 0.25; },
  shoot(w, m, p) { shot(w, m, p, 0); },
  volley(w, m, p) { for (const a of [-0.3, 0, 0.3]) shot(w, m, p, a); },
  lob(w, m, p) { w.map.hazards.push({ x: p.x, y: p.y, r: 22, t: 0, arm: 0.9, life: 1.2, dmg: m.damage * 1.4, src: m }); },
  trail(w, m) { w.map.hazards.push({ x: m.x, y: m.y, r: 12, t: 0, arm: 0, life: 3, dmg: m.damage * 0.4, src: m, tick: true }); },
  heal_allies(w, m) { for (const o of w.map.mobs) if (o.alive && dist(o, m) < 80) o.hp = Math.min(o.hpMax, o.hp + o.hpMax * 0.25); },
  buff_allies(w, m) { for (const o of w.map.mobs) if (o.alive && dist(o, m) < 80) o.flags.buff = 5; },
  summon(w, m) {
    const kids = w.map.mobs.filter((o) => o.parent === m && o.alive).length;
    const of = m.boss ? w.map.mobs.find((o) => !o.minion) : m;   // a boss calls the chapter's monsters, not copies of itself (those could not die)
    if (kids < 2 && of) { const k = { ...of, statuses: {}, flags: {}, alive: true, parent: m, hp: of.hpMax * 0.3, hpMax: of.hpMax * 0.3, mech: ["swarm"], x: m.x + 10, y: m.y + 6, minion: true }; w.map.mobs.push(k); }
  },
  explode(w, m, p) { if (dist(m, p) < 30) { m.fuse = 0.6; } },
  steal(w, m, p) { if (dist(m, p) < 24 && w.game.gold > 0) { const t = Math.min(w.game.gold, 5 + m.level); w.game.gold -= t; m.loot = (m.loot || 0) + t; m.flee = 2.5; } },
  front_shield(w, m) { m.flags.shield = 3; m.guard = Math.sign(w.player.x - m.x) || 1; },
  shell(w, m) { m.flags.shell = 1.5; },
  drain(w, m, p) { if (dist(m, p) < 26) { const d = hurtPlayer(w, m.damage, m); m.hp = Math.min(m.hpMax, m.hp + d); } },
  blink(w, m, p) { const a = Math.random() * 6.28; const nx = p.x + Math.cos(a) * 28, ny = p.y + Math.sin(a) * 28; if (!blocked(w.map, nx, ny)) { m.x = nx; m.y = ny; } },
  pull(w, m, p) { const d = Math.max(1, dist(m, p)); if (d < 110) { p.kx = ((m.x - p.x) / d) * 150; p.ky = ((m.y - p.y) / d) * 150; } },
  charm(w, m, p) { if (dist(m, p) < 90) applyStatus(p, "confuse", m); },
  reflect(w, m) { m.flags.reflect = 1.5; },
  revive() {},
  split() {},
  stealth(w, m) { m.flags.hidden = 3; },
  mark(w, m, p) { if (dist(m, p) < 120) p.marked = true; },
  combo(w, m) { m.comboLeft = 3; m.comboT = 0; },
  swarm(w, m) { m.flags.buff = 2; },
  burrow(w, m, p) { m.flags.under = 1; m.popAt = { x: p.x, y: p.y }; },
};
function shot(w, m, p, a) {
  const d = Math.max(1, dist(m, p)), dx = (p.x - m.x) / d, dy = (p.y - m.y) / d, c = Math.cos(a), s = Math.sin(a);
  w.map.shots.push({ x: m.x, y: m.y, vx: (dx * c - dy * s) * 120, vy: (dx * s + dy * c) * 120, t: 0, dmg: m.damage, src: m, fx: (m.fxName && m.fxName.split("/")[0]) });
}

function useSkill(w, m) {
  const mech = m.mech && m.mech[0];
  if (!mech || !SKILLS[mech]) return;
  SKILLS[mech](w, m, w.player);
  fx(w.map, m.fxName, m.x, m.y, { flip: w.player.x < m.x });
  m.cast = 0.35;
}

function tickMob(w, m, dt) {
  const p = w.player;
  const go = (dx, dy) => { const x = m.x; moveBody(w.map, m, dx, dy); if (inCamp(w.map, m)) m.x = x; };   // monsters stop at the edge of the camp
  for (const k in m.flags) if ((m.flags[k] -= dt) <= 0) delete m.flags[k];
  if (m.fuse !== undefined) { m.fuse -= dt; if (m.fuse <= 0) { if (dist(m, p) < 36) hurtPlayer(w, m.damage * 2.5, m); m.hp = 0; m.fuse = undefined; fx(w.map, "explosions/big-explosion", m.x, m.y); killMob(w, m, true); } return; }
  if (m.flags.under) { if (m.flags.under < 0.1 && m.popAt && inCamp(w.map, m.popAt)) m.popAt = null; if (m.flags.under < 0.1 && m.popAt) { m.x = m.popAt.x; m.y = m.popAt.y; if (dist(m, p) < 18) hurtPlayer(w, m.damage * 1.5, m); m.popAt = null; } return; }
  const d = dist(m, p), aggro = m.flags.hidden ? 40 : 120;
  m.cd -= dt * (m.flags.buff ? 1.6 : 1);
  if (m.comboLeft > 0) { m.comboT -= dt; if (m.comboT <= 0 && d < 26) { hurtPlayer(w, m.damage * 0.6, m); m.comboLeft--; m.comboT = 0.48; } else if (d >= 26) m.comboLeft = 0; }
  if (m.dashT > 0) { m.dashT -= dt; go(m.vx * dt, m.vy * dt); if (d < 16) hurtPlayer(w, m.damage * 1.3, m); return; }
  let tx = m.home.x, ty = m.home.y, sp = m.speed * (m.flags.buff ? 1.4 : 1) * 0.6;
  if (m.flee > 0) { m.flee -= dt; tx = m.x + (m.x - p.x); ty = m.y + (m.y - p.y); sp = m.speed * 1.5; }
  else if (d < aggro && !p.dead && !inCamp(w.map, p)) { const to = wayTo(w.map, m, p); tx = to.x; ty = to.y; sp = m.speed * (m.flags.buff ? 1.4 : 1); if (m.cd <= 0) { useSkill(w, m); m.cd = m.cdMax; } }
  const dd = Math.hypot(tx - m.x, ty - m.y); if (wades(w.map, m)) sp *= WADE;
  if (dd > (tx === p.x && ty === p.y || !(d < aggro) ? 14 : 1)) go(((tx - m.x) / dd) * sp * dt, ((ty - m.y) / dd) * sp * dt);
  m.hit -= dt;
  if (d < 16 && m.hit <= 0 && !p.dead) { hurtPlayer(w, m.damage, m); m.hit = 1.1; }
}
function killMob(w, m, exploded) {
  m.alive = false;
  const mech = m.mech && m.mech[0];
  if (mech === "revive" && !m.revived) { m.revived = true; m.alive = true; m.hp = m.hpMax * 0.5; fx(w.map, "spawn/poof", m.x, m.y); return; }
  if (mech === "split" && !m.minion) for (const o of [-8, 8]) w.map.mobs.push({ ...m, alive: true, minion: true, statuses: {}, flags: {}, x: m.x + o, y: m.y, hp: m.hpMax * 0.35, hpMax: m.hpMax * 0.35, mech: ["swarm"] });
  if (m.minion) return;
  w.map.kills++;
  w.game.gold += 2 + m.level + (m.loot || 0);
  if (gainXp(w.game, 3 + m.level)) { fx(w.map, "ui/level-up", w.player.x, w.player.y); w.toast = "Lên cấp " + w.game.level; const s = playerStats(w.game); w.player.hp += s.hpMax - w.player.hpMax; w.player.hpMax = s.hpMax; }
  if (!exploded) fx(w.map, "spawn/poof", m.x, m.y);
  if (w.map.kind !== "boss" && w.map.kills >= w.map.target && !w.map.gate.open) { w.map.gate.open = true; w.toast = "Lối ra phía đông đã mở"; }
}
function gainXp(g, n) { const was = g.level; g.xp += n; while (g.xp >= g.level * 25) { g.xp -= g.level * 25; g.level++; } return g.level > was; }

function hitMob(w, m, dmg, from) {
  if (!m.alive || m.flags.under) return 0;
  if (m.flags.shell) return 0;
  if (m.flags.reflect) { hurtPlayer(w, dmg * 0.5, m); return 0; }
  if (m.flags.shield) { if (Math.sign(w.player.x - m.x || m.guard) === m.guard) dmg *= 0.3; }   // held to the side it was raised on: go round it
  m.hp -= dmg; m.flinch = 0.2; m.flags.hidden && delete m.flags.hidden;
  const d = Math.max(1, dist(m, from)); moveBody(w.map, m, ((m.x - from.x) / d) * 6, ((m.y - from.y) / d) * 6);
  if (m.hp <= 0) { m.boss ? null : killMob(w, m); }
  return dmg;
}

const BOSS_SWAP = { revive: "lob", split: "summon", explode: "lob", burrow: "lob", steal: "dash" };   // skills that make no sense for a boss
function tickBoss(w, b, dt) {
  if (!b.alive || !w.map.gate.open) return;
  const p = w.player, d = dist(b, p);
  for (const k in b.flags) if ((b.flags[k] -= dt) <= 0) delete b.flags[k];   // without this one shell made the boss unbeatable
  if (b.comboLeft > 0) { b.comboT -= dt; if (b.comboT <= 0 && d < 30) { hurtPlayer(w, b.damage * 0.6, b); b.comboLeft--; b.comboT = 0.48; } else if (d >= 30) b.comboLeft = 0; }
  if (b.dashT > 0) { b.dashT -= dt; moveBody(w.map, b, b.vx * dt, b.vy * dt); if (d < 20) hurtPlayer(w, b.damage * 1.3, b); }
  const frac = b.hp / b.hpMax;
  const want = frac <= b.second / 2 && b.phases >= 3 ? 3 : frac <= b.second ? 2 : 1;
  if (want > b.phase) { b.phase = want; w.toast = b.name + " vào giai đoạn " + want; fx(w.map, b.ultimate, b.x, b.y); }
  b.cd -= dt * (1 + 0.35 * (b.phase - 1));
  if (b.wind > 0) {   // the blow is announced: he stands and gathers it, then lets go
    b.wind -= dt; b.hit = Math.max(b.hit || 0, b.wind); if (b.hp > 0) { if (b.wind <= 0) SKILLS[b.next](w, b, p); return; }
  }
  if (d < 170 && b.cd <= 0) {
    b.cd = 3; b.casts = (b.casts || 0) + 1;
    if (b.ultimate && b.casts % 3 === 0) {
      w.map.hazards.push({ x: p.x, y: p.y, r: 34 + 8 * b.phase, t: 0, arm: 1.1, life: 1.4, dmg: b.damage * 1.6, src: b, fxName: b.ultimate });
    } else {
      const mech = b.mechs[(b.t || 0) % Math.max(1, b.mechs.length)], name = mech && (BOSS_SWAP[mech[0]] || mech[0]);
      if (SKILLS[name]) { b.next = name; b.wind = b.cast = 0.45; }   // the boss itself casts, so a dash moves it and a shell wears off
      b.t = (b.t || 0) + 1;
    }
  }
  if (d > 18 && !(b.wind > 0)) { const to = wayTo(w.map, b, p), n = dist(b, to) || 1; moveBody(w.map, b, ((to.x - b.x) / n) * b.speed * dt, ((to.y - b.y) / n) * b.speed * dt); }
  b.hit = (b.hit || 0) - dt;
  if (d < 22 && b.hit <= 0) { hurtPlayer(w, b.damage, b); b.hit = 1; }
  if (b.hp <= 0) { b.alive = false; finishMap(w); }
}
function finishMap(w) {
  const g = w.game, map = w.map, n = map.stage, ch = chapterOf(n);
  if (map.done) return;
  map.done = true;
  if (!g.cleared.includes(n)) g.cleared.push(n);
  g.unlocked = Math.max(g.unlocked, n + 1);
  g.gold += map.kind === "boss" ? 50 * ch : 5 * ch;
  fx(map, "ui/confetti", map.kind === "boss" ? map.boss.x : w.player.x, map.kind === "boss" ? map.boss.y : w.player.y);
  w.scene = map.kind === "boss" ? "legend" : "cleared";
}

// Player input: { x, y } move, attack, dash, potion; one tick.
function tick(w, input, dt) {
  const p = w.player, map = w.map, g = w.game;
  w.time = (w.time || 0) + dt;
  if (w.scene !== "play") return;
  for (const s in p.statuses) {
    if (DOT[s]) p.hp -= DOT[s] * dt * (1 + 0.15 * (map.pack.map - 1) + 0.01 * (map.beat - 1));
    if ((p.statuses[s] -= dt) <= 0) delete p.statuses[s];
  }
  if (p.hp <= 0 && !p.dead) { p.hp = 0; p.dead = true; }
  if (p.dead) { w.scene = "dead"; return; }
  p.inv -= dt; p.swing -= dt; p.dashCd -= dt;
  const held = p.statuses.stun || p.statuses.sleep || p.statuses.freeze, stuck = p.statuses.root || held;   // tied feet leave the hands free
  p.free = stuck ? 0 : p.wasStuck ? FREE : (p.free || 0) - dt; p.wasStuck = !!stuck; p.flinch -= dt; map.boss.flinch -= dt; for (const m of map.mobs) m.flinch -= dt;
  let mx = input.x || 0, my = input.y || 0;
  if (p.statuses.confuse) { mx = -mx; my = -my; }
  const len = Math.hypot(mx, my);
  if (len) p.face = { x: mx / len, y: my / len };
  let sp = playerStats(g).speed * (p.statuses.slow ? 0.5 : 1) * (wades(map, p) && p.dash <= 0 ? WADE : 1);
  if (p.dash > 0) { p.dash -= dt; sp *= 3.2; mx = p.face.x; my = p.face.y; }
  if (!stuck && (len || p.dash > 0)) { const n = Math.hypot(mx, my) || 1; moveBody(map, p, (mx / n) * sp * dt, (my / n) * sp * dt); }
  if (p.kx || p.ky) { const k = Math.pow(0.85, 60 * dt), s = (1 - k) / 9.75; moveBody(map, p, p.kx * s, p.ky * s); p.kx *= k; p.ky *= k; if (Math.abs(p.kx) + Math.abs(p.ky) < 4) p.kx = p.ky = 0; }
  if (input.dash && p.dashCd <= 0 && !stuck && !p.statuses.silence) { p.dash = 0.18; p.dashCd = 0.9; p.inv = Math.max(p.inv, 0.25); }
  if (input.potion && g.potions > 0 && p.hp < p.hpMax) { g.potions--; p.hp = Math.min(p.hpMax, p.hp + p.hpMax * 0.45); fx(map, "pickups/potion", p.x, p.y); }
  if (input.attack && p.swing <= -0.05 && !held) {
    p.swing = 0.25;
    const ax = p.x + p.face.x * 16, ay = p.y + p.face.y * 16, atk = playerStats(g).attack;
    fx(map, "impacts/hit-spark", ax, ay);
    for (const m of map.mobs) if (m.alive && Math.hypot(m.x - ax, m.y - ay) < 20 && !(m.flags.hidden && dist(m, p) > 30)) hitMob(w, m, atk, p);
    if (map.boss.alive && map.gate.open && Math.hypot(map.boss.x - ax, map.boss.y - ay) < 26) hitMob(w, map.boss, atk, p);
  }
  for (const m of map.mobs) if (m.alive) tickMob(w, m, dt);
  map.mobs = map.mobs.filter((m) => m.alive || !m.minion);
  for (const s of map.shots) { s.t += dt; s.x += s.vx * dt; s.y += s.vy * dt; if (dist(s, p) < 10) { hurtPlayer(w, s.dmg, s.src); s.t = 9; } else if (blocked(map, s.x, s.y, true)) s.t = 9; }
  map.shots = map.shots.filter((s) => s.t < 2.5);
  for (const z of map.hazards) {
    z.t += dt;
    if (z.t >= z.arm && !z.fired && dist(z, p) < z.r) { if (!z.tick) { hurtPlayer(w, z.dmg, z.src); z.fired = true; if (z.fxName) fx(map, z.fxName, z.x, z.y); } else hurtPlayer(w, z.dmg, z.src); }
    if (z.t >= z.arm && !z.tick && !z.fired) { z.fired = true; if (z.fxName) fx(map, z.fxName, z.x, z.y); }
  }
  map.hazards = map.hazards.filter((z) => z.t < z.life);
  tickBoss(w, map.boss, dt);
  if (p.dead && !map.done) w.scene = "dead";   // both fell at once: the victory stands
  else if (map.kind !== "boss" && map.gate.open && p.x > (W - 1.6) * TILE) finishMap(w);
  for (const f of map.fx) f.t += dt;
  map.fx = map.fx.filter((f) => f.t < 2);
}

function nearNpc(w) { let best = null; for (const n of w.map.npcs) { const d = dist(n, w.player); if (d < 26 && (!best || d < best.d)) best = { n, d }; } return best && best.n; }
// Talk or use a camp service; returns what to show.
function interact(w, npc, action) {
  const g = w.game, map = w.map;
  if (!npc) return null;
  map.visited[npc.id] = true;
  if (npc.lines) { map.talked[npc.id] = true; return { kind: "talk", name: npc.name, lines: npc.lines }; }
  if (npc.service === "chest") {
    if (action === "deposit") { g.chest.gold += g.gold; g.gold = 0; g.chest.potions += g.potions; g.potions = 0; }
    if (action === "withdraw") { g.gold += g.chest.gold; g.chest.gold = 0; g.potions += g.chest.potions; g.chest.potions = 0; }
    return { kind: "chest", gold: g.gold, potions: g.potions, chest: { ...g.chest } };
  }
  if (npc.service === "market") {
    if (action === "buy" && g.gold >= POTION_COST) { g.gold -= POTION_COST; g.potions++; }
    return { kind: "market", gold: g.gold, potions: g.potions, price: POTION_COST };
  }
  if (npc.service === "smith") {
    if (action === "upgrade" && g.gold >= smithCost(g) && g.weapon < 10) { g.gold -= smithCost(g); g.weapon++; fx(map, "impacts/hit-spark", npc.x, npc.y); }
    return { kind: "smith", gold: g.gold, weapon: g.weapon, cost: smithCost(g), attack: playerStats(g).attack };
  }
  return null;
}
// 0 talk to the lead, 1 visit the camp services (story maps only), 2 hunt until the exit opens,
// 3 reach the exit / beat the boss, 4 done.
function questStep(w) {
  const m = w.map;
  if (m.done) return 4;
  if (m.kind !== "boss" && m.gate.open) return 3;   // whatever was skipped, the way on is open
  if (m.kind === "story" && !m.talked.lead) return 0;
  if (m.kind === "story" && !(m.visited.chest && m.visited.market && m.visited.smith)) return 1;
  if (m.kind !== "boss" && !m.gate.open) return 2;
  if (m.kind === "boss" && m.boss.alive) return 3;
  return m.kind === "boss" ? 4 : 3;
}
// Dying sends Cai back to camp; carried gold is lost, the chest keeps its gold.
function respawn(w) {
  w.game.gold = Math.floor(w.game.gold / 2);
  w.player = newPlayer(w.game, w.map); w.scene = "play";
}
function startMap(game, n) {
  const pack = game.packs.find((p) => p.map === chapterOf(n));
  if (!pack) return null;
  game.mapIndex = n;
  const map = buildMap(game, pack, n);
  return { game, map, player: newPlayer(game, map), scene: "play", time: 0 };
}

const API = { MAPS, wades, hits, blocked, FEET, bossHP, TILE, W, H, FRAME_TOP, FRAME_BOTTOM, CAMP_W, ARENA_X, MECH, STAGES, LAYOUTS, GROUNDS, FEATURES, LIGHTS, terrainOf, ROT_READY: !!ROT, chapterOf, beatOf, stageKind, huntKinds, rosterFor, rosterTop, bossCorners, LANDMARKS, habitatOf, zoneOf, mobCount, newGame, startMap, tick, interact, nearNpc, questStep, respawn, playerStats, smithCost, POTION_COST, SKILLS, hitMob, killMob, hash, rng, blocked, applyStatus, spawnMob, obstacleKinds };
if (typeof module !== "undefined" && module.exports) module.exports = API; else root.Avalon19 = API;
})(typeof window !== "undefined" ? window : globalThis);
