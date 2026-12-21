// Avalon 19 story mode: game rules only (no DOM), so node can test them.
// Content comes from the staff packs (story19/packs/mapNN.json); this file only runs it.
(function (root) {
"use strict";
const TILE = 16, W = 40, H = 28, CAMP_W = 11, ARENA_X = 31;
const MECH = ["dash","shoot","volley","lob","trail","heal_allies","buff_allies","summon","explode","steal","front_shield","shell","drain","blink","pull","charm","reflect","revive","split","stealth","mark","combo","swarm","burrow"];
const DOT = { burn: 3, poison: 2, bleed: 2.5 };
const STATUS_TIME = { burn: 3, poison: 4, bleed: 3, slow: 2.5, root: 1.2, stun: 0.8, sleep: 2.5, blind: 3, confuse: 2.5, silence: 3, freeze: 1, knockback: 0 };

function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function hash(str) { let h = 2166136261; for (const c of String(str)) { h ^= c.codePointAt(0); h = Math.imul(h, 16777619); } return h >>> 0; }
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function newGame(packs, save) {
  const g = { packs, mapIndex: 0, gold: 20, chest: { gold: 0, potions: 0 }, potions: 1, weapon: 1, level: 1, xp: 0,
    cleared: [], unlocked: 1, log: [] };
  if (save) Object.assign(g, save);
  return g;
}
function playerStats(g) {
  const hpMax = 90 + g.level * 12;
  return { hpMax, attack: 8 + g.weapon * 6 + g.level * 2, speed: 78 };
}
function smithCost(g) { return 30 * g.weapon * g.weapon; }
const POTION_COST = 15;

// One map from one staff pack.
function buildMap(g, pack) {
  const R = rng(hash(pack.name) ^ pack.map * 7919);
  const solid = new Uint8Array(W * H);
  for (let x = 0; x < W; x++) { solid[x] = 1; solid[(H - 1) * W + x] = 1; }
  for (let y = 0; y < H; y++) { solid[y * W] = 1; solid[y * W + W - 1] = 1; }
  // the arena wall, with a gate that opens after the hunt
  const gate = { x: ARENA_X, y0: 12, y1: 15, open: false };
  for (let y = 1; y < H - 1; y++) if (y < gate.y0 || y > gate.y1) solid[y * W + ARENA_X] = 1;
  const props = [];
  const kinds = (pack.props || []).filter(Boolean);
  let tries = 0;
  while (kinds.length && props.length < 46 && tries++ < 2000) {
    const x = 1 + Math.floor(R() * (ARENA_X - 2)), y = 1 + Math.floor(R() * (H - 2));
    if (x < CAMP_W + 1 && y > 4 && y < H - 4) continue;        // keep the camp clear
    if (Math.abs(y - 13.5) < 2.5 && x > CAMP_W) continue;        // keep the road to the arena clear
    if (solid[y * W + x]) continue;
    const kind = kinds[props.length % kinds.length];
    props.push({ kind, x, y }); solid[y * W + x] = 1;
  }
  const c = (tx, ty) => ({ x: (tx + 0.5) * TILE, y: (ty + 0.5) * TILE });
  const npcs = [
    { id: "lead", name: pack.lead, ...c(5, 8), lines: lead(pack), hurt: pack.map === 1 },
    { id: "chest", name: "Rương kho đồ", ...c(2, 12), sign: (pack.signs || {}).chest || "chest", service: "chest" },
    { id: "market", name: "Chợ", ...c(2, 16), sign: (pack.signs || {}).market || "coin", service: "market" },
    { id: "smith", name: "Thợ rèn", ...c(2, 20), sign: (pack.signs || {}).smith || "anvil", service: "smith" },
  ];
  const folk = pack.folk ? [pack.folk.v1, pack.folk.v2, pack.folk.v3] : [];
  folk.forEach((line, i) => npcs.push({ id: "folk" + i, name: "Dân " + (i + 1), ...c(7 + (i % 2) * 2, 11 + i * 4), lines: [line] }));
  const st = pack.stats || {};
  const mobs = [];
  (pack.monsters || []).forEach((m, k) => {
    for (let j = 0; j < 6; j++) {
      let x, y, n = 0;
      do { x = CAMP_W + 2 + Math.floor(R() * (ARENA_X - CAMP_W - 3)); y = 2 + Math.floor(R() * (H - 4)); } while (solid[y * W + x] && n++ < 50);
      mobs.push(spawnMob(pack, m, k, c(x, y), R));
    }
  });
  const bd = pack.bossDesign || {};
  const boss = { boss: true, name: pack.boss, ...c(35, 13), hp: st.bossHP || 280, hpMax: st.bossHP || 280, phase: 1,
    phases: +bd.phases || 2, second: (+bd.second || 50) / 100, ultimate: bd.ultimate || null, cd: 3, speed: (st.speed || 42) * 0.8,
    damage: (st.damage || 5) * 2, statuses: {}, flags: {}, mechs: (pack.monsters || []).map((m) => [].concat(m.mechanic || [])).filter((x) => x.length), alive: true, t: 0 };
  return { pack, solid, props, npcs, mobs, boss, gate, kills: 0, fx: [], shots: [], hazards: [], talked: {}, visited: {}, done: false, legendSeen: false };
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
  return { x: 6.5 * TILE, y: 13.5 * TILE, hp: s.hpMax, hpMax: s.hpMax, face: { x: 1, y: 0 }, swing: 0, dash: 0, dashCd: 0,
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
  if (w.map.kills >= 30 && !w.map.gate.open) { w.map.gate.open = true; w.toast = "Cổng đấu trường đã mở"; }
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
  const g = w.game, n = w.map.pack.map;
  w.map.done = true;
  if (!g.cleared.includes(n)) g.cleared.push(n);
  g.unlocked = Math.max(g.unlocked, n + 1);
  g.gold += 50 * n;
  fx(w.map, "ui/confetti", w.map.boss.x, w.map.boss.y);
  w.scene = "legend";
}

// Player input: { x, y } move, attack, dash, potion; one tick.
function tick(w, input, dt) {
  const p = w.player, map = w.map, g = w.game;
  w.time = (w.time || 0) + dt;
  if (w.scene !== "play") return;
  for (const s in p.statuses) {
    if (DOT[s]) p.hp -= DOT[s] * dt * (1 + 0.15 * (map.pack.map - 1));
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
function questStep(w) {
  const m = w.map;
  if (!m.talked.lead) return 0;
  if (!(m.visited.chest && m.visited.market && m.visited.smith)) return 1;
  if (!m.gate.open) return 2;
  if (m.boss.alive) return 3;
  return 4;
}
// Dying sends Cai back to camp; carried gold is lost, the chest keeps its gold.
function respawn(w) {
  w.game.gold = Math.floor(w.game.gold / 2);
  w.player = newPlayer(w.game, w.map); w.scene = "play";
}
function startMap(game, n) {
  const pack = game.packs.find((p) => p.map === n);
  if (!pack) return null;
  game.mapIndex = n;
  const map = buildMap(game, pack);
  return { game, map, player: newPlayer(game, map), scene: "play", time: 0 };
}

const API = { TILE, W, H, CAMP_W, ARENA_X, MECH, newGame, startMap, tick, interact, nearNpc, questStep, respawn, playerStats, smithCost, POTION_COST, SKILLS, hitMob, killMob, hash, rng, blocked, applyStatus };
if (typeof module !== "undefined" && module.exports) module.exports = API; else root.Avalon19 = API;
})(typeof window !== "undefined" ? window : globalThis);
