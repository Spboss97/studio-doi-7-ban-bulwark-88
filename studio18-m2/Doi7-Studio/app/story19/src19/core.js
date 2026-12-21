// Avalon 19 story mode: game rules only (no DOM), so node can test them.
// Content comes from the staff packs (story19/packs/mapNN.json); this file only runs it.
(function (root) {
"use strict";
const TILE = 16, W = 40, H = 28, CAMP_W = 11, ARENA_X = 31;
const MECH = ["dash","shoot","volley","lob","trail","heal_allies","buff_allies","summon","explode","steal","front_shield","shell","drain","blink","pull","charm","reflect","revive","split","stealth","mark","combo","swarm","burrow"];
const DOT = { burn: 3, poison: 2, bleed: 2.5 };
const STATUS_TIME = { burn: 3, poison: 4, bleed: 3, slow: 2.5, root: 1.2, stun: 0.8, sleep: 2.5, blind: 3, confuse: 2.5, silence: 3, freeze: 1, knockback: 0 };

// rot.js (vendor/rot, BSD-3): cellular caves, digger rooms and simplex noise shape the obstacles
const ROT = root.ROT || (typeof require === "function" ? (() => { try { return require("../vendor/rot/rot.min.js"); } catch (e) { return null; } })() : null);
const LAYOUTS = ["grove", "boulders", "ruins", "canyon", "mixed"], DENSITY = { sparse: 0.7, normal: 1, dense: 1.3 };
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
function huntKinds(beat) {   // monster kinds (0-9, weakest first) on hunting ground 2-9: at most four
  const from = beat - 2, size = beat % 2 ? 3 : 4;
  const out = []; for (let k = from; k < Math.min(10, from + size); k++) out.push(k);
  return out;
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
  // exit on the right wall: opens after the hunt (story, hunt); the boss map has no exit
  const gate = kind === "boss" ? { x: -1, y0: 0, y1: -1, open: true } : { x: W - 1, y0: 12, y1: 15, open: false };
  for (let y = gate.y0; y <= gate.y1; y++) solid[y * W + gate.x] = 0;
  const startX = kind === "story" ? 6 : 2;
  // a winding road from the start to the exit stays clear, so every stage can be crossed
  let ry = 13, rx = startX;
  while (rx < W - 1) {
    for (let dy = -1; dy <= 1; dy++) keep[(ry + dy) * W + rx] = 1;
    if (R() < 0.35) { const ny = clamp(ry + (R() < 0.5 ? -1 : 1), 3, H - 4); for (let dy = -1; dy <= 1; dy++) keep[(ny + dy) * W + rx] = 1; ry = ny; } else rx++;
  }
  for (let y = 12; y <= 15; y++) for (let x = W - 4; x < W; x++) keep[y * W + x] = 1;
  const campW = kind === "story" ? CAMP_W : 3;
  for (let y = 1; y < H - 1; y++) for (let x = 1; x <= campW; x++) if (kind === "story" ? y > 4 && y < H - 4 : true) keep[y * W + x] = 1;
  if (kind === "boss") for (let y = 8; y <= 19; y++) for (let x = 29; x <= 38; x++) keep[y * W + x] = 1;   // the boss's clearing
  const props = [], kinds = obstacleKinds(pack), deco = (pack.props || []).filter(Boolean);
  const put = (x, y, k) => { if (x < 1 || y < 1 || x >= W - 1 || y >= H - 1 || solid[y * W + x] || keep[y * W + x]) return false; solid[y * W + x] = 1; props.push({ kind: k, x, y }); return true; };
  const any = (list) => list[Math.floor(R() * list.length)];
  // the layout the staff chose for this stage (pack.layout s2..s9), shaped with rot.js
  const layout = (pack.layout || {})["s" + beat] || (kind === "hunt" ? LAYOUTS[(beat + pack.map) % 4] : "mixed");
  const dens = DENSITY[(pack.density || {})["s" + beat]] || 1, x0 = campW + 2, x1 = W - 3;
  const inField = (x, y) => x >= x0 && x <= x1 && y >= 2 && y <= H - 3;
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
    if (y > 3 && y < H - 4 && x > 3 && x < W - 4 && R() < 0.7) continue;
    if (put(x, y, deco[i % deco.length])) i++;
  }
  const c = (tx, ty) => ({ x: (tx + 0.5) * TILE, y: (ty + 0.5) * TILE });
  const npcs = [];
  if (kind === "story") {
    npcs.push({ id: "lead", name: pack.lead, ...c(5, 8), lines: lead(pack), hurt: pack.map === 1 },
      { id: "chest", name: "Rương kho đồ", ...c(2, 12), sign: (pack.signs || {}).chest || "chest", service: "chest" },
      { id: "market", name: "Chợ", ...c(2, 16), sign: (pack.signs || {}).market || "coin", service: "market" },
      { id: "smith", name: "Thợ rèn", ...c(2, 20), sign: (pack.signs || {}).smith || "anvil", service: "smith" });
    const folk = pack.folk ? [pack.folk.v1, pack.folk.v2, pack.folk.v3] : [];
    folk.forEach((line, i) => npcs.push({ id: "folk" + i, name: "Dân " + (i + 1), ...c(7 + (i % 2) * 2, 11 + i * 4), lines: [line] }));
  }
  // tiles Cai can reach from the start; closed pockets left by the layout get no monsters
  const reach = new Uint8Array(W * H), q = [startX + 13 * W]; reach[q[0]] = 1;
  while (q.length) { const i = q.pop(), x = i % W, y = (i / W) | 0; for (const j of [i - 1, i + 1, i - W, i + W]) { const jx = j % W; if (j < 0 || j >= W * H || Math.abs(jx - x) > 1 || reach[j] || solid[j]) continue; reach[j] = 1; q.push(j); } }
  const sp = { ...pack, stats: st }, mobs = [], monsters = pack.monsters || [];
  const types = kind === "story" ? [0, 1] : kind === "boss" ? [8, 9] : huntKinds(beat), each = kind === "story" ? 5 : kind === "boss" ? 3 : beat % 2 ? 8 : 6;
  for (const k of types) {
    const m = monsters[k]; if (!m) continue;
    for (let j = 0; j < each; j++) {
      let x, y, n = 0;
      do { x = campW + 3 + Math.floor(R() * (W - campW - 5)); y = 2 + Math.floor(R() * (H - 4)); } while ((solid[y * W + x] || !reach[y * W + x] || (kind === "boss" && x > 28)) && n++ < 200);
      mobs.push(spawnMob(sp, m, k, c(x, y), R));
    }
  }
  const target = kind === "story" ? Math.min(8, mobs.length) : kind === "hunt" ? Math.ceil(mobs.length * 0.75) : 0;
  const bd = pack.bossDesign || {}, bstats = pack.stats || {};
  const boss = { boss: true, name: pack.boss, ...c(34, 13), hp: bstats.bossHP || 280, hpMax: bstats.bossHP || 280, phase: 1,
    phases: +bd.phases || 2, second: (+bd.second || 50) / 100, ultimate: bd.ultimate || null, cd: 3, speed: (st.speed || 42) * 0.8,
    damage: (st.damage || 5) * 2, statuses: {}, flags: {}, mechs: monsters.map((m) => [].concat(m.mechanic || [])).filter((x) => x.length), alive: kind === "boss", t: 0 };
  return { pack, stage, beat, kind, layout, target, startX, solid, keep, props, npcs, mobs, boss, gate, kills: 0, fx: [], shots: [], hazards: [], talked: {}, visited: {}, done: false, legendSeen: false };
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
  return { x: ((map && map.startX) || 6) * TILE + TILE / 2, y: 13.5 * TILE, hp: s.hpMax, hpMax: s.hpMax, face: { x: 1, y: 0 }, swing: 0, dash: 0, dashCd: 0,
    statuses: {}, marked: false, inv: 0, dead: false };
}

function blocked(map, x, y) {
  const tx = Math.floor(x / TILE), ty = Math.floor(y / TILE);
  if (tx < 0 || ty < 0 || tx >= W || ty >= H) return true;
  if (tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1) return !map.gate.open;
  return !!map.solid[ty * W + tx];
}
function moveBody(map, b, dx, dy) {
  if (!blocked(map, b.x + dx, b.y)) b.x += dx;
  if (!blocked(map, b.x, b.y + dy)) b.y += dy;
}
function fx(map, name, x, y, extra) { if (name) map.fx.push({ name, x, y, t: 0, ...extra }); }

function applyStatus(p, s, src) {
  if (!s || s === "none") return;
  if (s === "knockback") {
    const d = Math.max(1, dist(p, src)); p.kx = ((p.x - src.x) / d) * 160; p.ky = ((p.y - src.y) / d) * 160; return;
  }
  p.statuses[s] = STATUS_TIME[s] || 2;
}
function hurtPlayer(world, dmg, src) {
  const p = world.player;
  if (p.inv > 0 || p.dead) return 0;
  let d = dmg * (p.marked ? 2 : 1); p.marked = false;
  if (p.statuses.sleep) delete p.statuses.sleep;
  p.hp -= d; p.inv = 0.45;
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
    if (kids < 2) { const k = { ...m, statuses: {}, flags: {}, parent: m, hp: m.hpMax * 0.3, hpMax: m.hpMax * 0.3, mech: ["swarm"], x: m.x + 10, y: m.y + 6, minion: true }; w.map.mobs.push(k); }
  },
  explode(w, m, p) { if (dist(m, p) < 30) { m.fuse = 0.6; } },
  steal(w, m, p) { if (dist(m, p) < 24 && w.game.gold > 0) { const t = Math.min(w.game.gold, 5 + m.level); w.game.gold -= t; m.loot = (m.loot || 0) + t; m.flee = 2.5; } },
  front_shield(w, m) { m.flags.shield = 3; },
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
  for (const k in m.flags) if ((m.flags[k] -= dt) <= 0) delete m.flags[k];
  if (m.fuse !== undefined) { m.fuse -= dt; if (m.fuse <= 0) { if (dist(m, p) < 36) hurtPlayer(w, m.damage * 2.5, m); m.hp = 0; m.fuse = undefined; fx(w.map, "explosions/big-explosion", m.x, m.y); killMob(w, m, true); } return; }
  if (m.flags.under) { if (m.flags.under < 0.1 && m.popAt) { m.x = m.popAt.x; m.y = m.popAt.y; if (dist(m, p) < 18) hurtPlayer(w, m.damage * 1.5, m); m.popAt = null; } return; }
  const d = dist(m, p), aggro = m.flags.hidden ? 40 : 120;
  m.cd -= dt * (m.flags.buff ? 1.6 : 1);
  if (m.comboLeft > 0) { m.comboT -= dt; if (m.comboT <= 0 && d < 26) { hurtPlayer(w, m.damage * 0.6, m); m.comboLeft--; m.comboT = 0.18; } else if (d >= 26) m.comboLeft = 0; }
  if (m.dashT > 0) { m.dashT -= dt; moveBody(w.map, m, m.vx * dt, m.vy * dt); if (d < 16) hurtPlayer(w, m.damage * 1.3, m); return; }
  let tx = m.home.x, ty = m.home.y, sp = m.speed * (m.flags.buff ? 1.4 : 1) * 0.6;
  if (m.flee > 0) { m.flee -= dt; tx = m.x + (m.x - p.x); ty = m.y + (m.y - p.y); sp = m.speed * 1.5; }
  else if (d < aggro && !p.dead) { tx = p.x; ty = p.y; sp = m.speed * (m.flags.buff ? 1.4 : 1); if (m.cd <= 0) { useSkill(w, m); m.cd = m.cdMax; } }
  const dd = Math.hypot(tx - m.x, ty - m.y);
  if (dd > 14) moveBody(w.map, m, ((tx - m.x) / dd) * sp * dt, ((ty - m.y) / dd) * sp * dt);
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
  gainXp(w.game, 3 + m.level);
  if (!exploded) fx(w.map, "spawn/poof", m.x, m.y);
  if (w.map.kind !== "boss" && w.map.kills >= w.map.target && !w.map.gate.open) { w.map.gate.open = true; w.toast = "Lối ra phía đông đã mở"; }
}
function gainXp(g, n) { g.xp += n; while (g.xp >= g.level * 25) { g.xp -= g.level * 25; g.level++; } }

function hitMob(w, m, dmg, from) {
  if (!m.alive || m.flags.under) return 0;
  if (m.flags.shell) return 0;
  if (m.flags.reflect) { hurtPlayer(w, dmg * 0.5, m); return 0; }
  if (m.flags.shield) { const fx_ = w.player.x - m.x, facing = Math.sign(fx_) === Math.sign(m.vx || fx_); if (facing) dmg *= 0.3; }
  m.hp -= dmg; m.flags.hidden && delete m.flags.hidden;
  const d = Math.max(1, dist(m, from)); moveBody(w.map, m, ((m.x - from.x) / d) * 6, ((m.y - from.y) / d) * 6);
  if (m.hp <= 0) { m.boss ? null : killMob(w, m); }
  return dmg;
}

function tickBoss(w, b, dt) {
  if (!b.alive || !w.map.gate.open) return;
  const p = w.player, d = dist(b, p);
  const frac = b.hp / b.hpMax;
  const want = frac <= b.second / 2 && b.phases >= 3 ? 3 : frac <= b.second ? 2 : 1;
  if (want > b.phase) { b.phase = want; w.toast = b.name + " vào giai đoạn " + want; fx(w.map, b.ultimate, b.x, b.y); }
  b.cd -= dt * (1 + 0.35 * (b.phase - 1));
  if (d < 170 && b.cd <= 0) {
    b.cd = 3;
    if (b.ultimate && (b.t = (b.t || 0) + 1) % 3 === 0) {
      w.map.hazards.push({ x: p.x, y: p.y, r: 34 + 8 * b.phase, t: 0, arm: 1.1, life: 1.4, dmg: b.damage * 1.6, src: b, fxName: b.ultimate });
    } else {
      const mech = b.mechs[(b.t || 0) % Math.max(1, b.mechs.length)];
      const m = mech && SKILLS[mech[0]];
      if (m) m(w, { ...b, mech, status: [], hpMax: b.hpMax, level: 10, fxName: null }, p);
      b.t = (b.t || 0) + 1;
    }
  }
  if (d > 18) moveBody(w.map, b, ((p.x - b.x) / d) * b.speed * dt, ((p.y - b.y) / d) * b.speed * dt);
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
  const stuck = p.statuses.root || p.statuses.stun || p.statuses.sleep || p.statuses.freeze;
  let mx = input.x || 0, my = input.y || 0;
  if (p.statuses.confuse) { mx = -mx; my = -my; }
  const len = Math.hypot(mx, my);
  if (len) p.face = { x: mx / len, y: my / len };
  let sp = playerStats(g).speed * (p.statuses.slow ? 0.5 : 1);
  if (p.dash > 0) { p.dash -= dt; sp *= 3.2; mx = p.face.x; my = p.face.y; }
  if (!stuck && (len || p.dash > 0)) moveBody(map, p, (mx / (len || 1)) * sp * dt, (my / (len || 1)) * sp * dt);
  if (p.kx || p.ky) { moveBody(map, p, p.kx * dt, p.ky * dt); p.kx *= 0.85; p.ky *= 0.85; if (Math.abs(p.kx) + Math.abs(p.ky) < 4) p.kx = p.ky = 0; }
  if (input.dash && p.dashCd <= 0 && !stuck && !p.statuses.silence) { p.dash = 0.18; p.dashCd = 0.9; p.inv = 0.25; }
  if (input.potion && g.potions > 0 && p.hp < p.hpMax) { g.potions--; p.hp = Math.min(p.hpMax, p.hp + p.hpMax * 0.45); fx(map, "pickups/potion", p.x, p.y); }
  if (input.attack && p.swing <= -0.05 && !stuck) {
    p.swing = 0.25;
    const ax = p.x + p.face.x * 16, ay = p.y + p.face.y * 16, atk = playerStats(g).attack;
    fx(map, "impacts/hit-spark", ax, ay);
    for (const m of map.mobs) if (m.alive && Math.hypot(m.x - ax, m.y - ay) < 20 && !(m.flags.hidden && dist(m, p) > 30)) hitMob(w, m, atk, p);
    if (map.boss.alive && map.gate.open && Math.hypot(map.boss.x - ax, map.boss.y - ay) < 26) hitMob(w, map.boss, atk, p);
  }
  for (const m of map.mobs) if (m.alive) tickMob(w, m, dt);
  map.mobs = map.mobs.filter((m) => m.alive || !m.minion);
  for (const s of map.shots) { s.t += dt; s.x += s.vx * dt; s.y += s.vy * dt; if (dist(s, p) < 10) { hurtPlayer(w, s.dmg, s.src); s.t = 9; } else if (blocked(map, s.x, s.y)) s.t = 9; }
  map.shots = map.shots.filter((s) => s.t < 2.5);
  for (const z of map.hazards) {
    z.t += dt;
    if (z.t >= z.arm && !z.fired && dist(z, p) < z.r) { if (!z.tick) { hurtPlayer(w, z.dmg, z.src); z.fired = true; if (z.fxName) fx(map, z.fxName, z.x, z.y); } else hurtPlayer(w, z.dmg, z.src); }
    if (z.t >= z.arm && !z.tick && !z.fired) { z.fired = true; if (z.fxName) fx(map, z.fxName, z.x, z.y); }
  }
  map.hazards = map.hazards.filter((z) => z.t < z.life);
  tickBoss(w, map.boss, dt);
  if (p.dead) w.scene = "dead";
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
    if (action === "upgrade" && g.gold >= smithCost(g) && g.weapon < 10) { g.gold -= smithCost(g); g.weapon++; fx(map, "ui/level-up", npc.x, npc.y); }
    return { kind: "smith", gold: g.gold, weapon: g.weapon, cost: smithCost(g), attack: playerStats(g).attack };
  }
  return null;
}
// 0 talk to the lead, 1 visit the camp services (story maps only), 2 hunt until the exit opens,
// 3 reach the exit / beat the boss, 4 done.
function questStep(w) {
  const m = w.map;
  if (m.done) return 4;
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

const API = { TILE, W, H, CAMP_W, ARENA_X, MECH, STAGES, LAYOUTS, ROT_READY: !!ROT, chapterOf, beatOf, stageKind, huntKinds, newGame, startMap, tick, interact, nearNpc, questStep, respawn, playerStats, smithCost, POTION_COST, SKILLS, hitMob, killMob, hash, rng, blocked, applyStatus, spawnMob, obstacleKinds };
if (typeof module !== "undefined" && module.exports) module.exports = API; else root.Avalon19 = API;
})(typeof window !== "undefined" ? window : globalThis);
