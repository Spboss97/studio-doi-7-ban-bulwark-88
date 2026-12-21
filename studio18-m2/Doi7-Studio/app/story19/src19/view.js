// Avalon 19 story mode: drawing, input and screens. Rules live in core.js, content in the staff packs.
(function () {
"use strict";
const A = window.Avalon19, P = window.PFX, PACKS = window.AVALON19_PACKS || [];
const VW = 320, VH = 180, T = A.TILE;
const cv = document.getElementById("view"), ctx = cv.getContext("2d");
const S = 4;   // logical 320x180, drawn at 4x so the painted Avalon art stays sharp
cv.width = VW * S; cv.height = VH * S; ctx.imageSmoothingEnabled = false;
const $ = (id) => document.getElementById(id);
const SAVE = "avalon19-save";
const STATUS_VI = { burn: "Bỏng", poison: "Độc", bleed: "Chảy máu", slow: "Chậm", root: "Trói chân", stun: "Choáng", sleep: "Ngủ", blind: "Mù", confuse: "Rối trí", silence: "Câm lặng", freeze: "Đóng băng" };
const ICON = { chest: "▣", coin: "◉", anvil: "⚒", bell: "🔔", skull: "☠", leaf: "❦" };

let save = null; try { save = JSON.parse(localStorage.getItem(SAVE) || "null"); } catch (e) {}
const game = A.newGame(PACKS, save && { gold: save.gold, chest: save.chest, potions: save.potions, weapon: save.weapon, level: save.level, xp: save.xp, cleared: save.cleared || [], unlocked: save.unlocked || 1, stages: save.stages }, window.AVALON19_WORLD);
let world = null, dialog = null, legendAt = 0;
function store() { try { const { packs, ...rest } = game; localStorage.setItem(SAVE, JSON.stringify(rest)); } catch (e) {} }

// ---------- Avalon-17 painted art (units.png, boss.png, fields.png, cover.png)
const ART = window.AVALON_ART, IMG = {}, TILES = {};
if (ART) for (const k in ART.png) { const i = new Image(); i.onload = () => { IMG[k] = i; if (window.Legacy17Art) window.Legacy17Art[k] = i; if (k === "cover") coverMenu(); }; i.src = ART.png[k]; }
// Avalon-17's cutout skeleton (rig.js + pose.js): limbs swing, wind up, recoil and fall as in the old game.
const L17 = window.Legacy17, POSE = new WeakMap();
const L17E = { age: 0, hero: null, world: { design: window.AVALON19_DESIGN || {} }, s: { kit: { slots: [-1, -1] } } };
function rigged(body, k, x, y, h, dir, filter, opts = {}) {
  if (!L17 || !L17.ready() || k == null || k > 22) return false;
  let st = POSE.get(body);
  if (!st) { st = { i: Math.random() * 9, footPhase: 0, strideWeight: 0, lx: body.x, ly: body.y, hp: 1 }; POSE.set(body, st); }
  const moved = Math.hypot(body.x - st.lx, body.y - st.ly); st.lx = body.x; st.ly = body.y;
  st.footPhase += moved * 6; st.strideWeight += ((moved > 0.05 ? 1 : 0) - st.strideWeight) * 0.2;
  st.kind = Math.max(0, Math.min(11, k - 1)); st.boss = !!opts.boss; st.skill = opts.skill || "attack";
  st.x = body.x; st.y = body.y; st.hp = body.hp > 0 ? body.hp : 0;
  if (body.hit > 0 && !st.hurt) st.hurtAt = L17E.age; st.hurt = body.hit > 0;
  if (opts.cast) { st.wind = opts.cast; st.delay = 0.6; } else if (st.wind) { st.wind = 0; st.struck = L17E.age; }
  if (opts.swing) st.swingAt = st.swingAt && L17E.age - st.swingAt < 300 ? st.swingAt : L17E.age;
  if (opts.dash) st.evadeAt = st.evadeAt && L17E.age - st.evadeAt < 300 ? st.evadeAt : L17E.age;
  const hero = k === 0; if (hero) L17E.hero = st;
  try {
    ctx.save(); ctx.fillStyle = "rgba(0,0,0,.35)"; ctx.beginPath(); ctx.ellipse(x, y, h * 0.32, Math.max(1.5, h * 0.07), 0, 0, 7); ctx.fill();
    if (filter) ctx.filter = filter; L17.setCtx(ctx);
    L17.articulated(ctx, L17E, st, k, x, y, h, dir);
    ctx.restore(); return true;
  } catch (e) { ctx.restore(); console.warn("rig", k, e); return false; }
}
function coverMenu() { $("menu").style.background = `linear-gradient(rgba(10,16,18,.72),rgba(10,16,18,.92)),center/cover url(${ART.png.cover})`; }
function unitTile(k) {
  if (TILES[k]) return TILES[k];
  const [x, y, w, h] = ART.frames[k], c = document.createElement("canvas"); c.width = w; c.height = h;
  const p = c.getContext("2d"), line = ART.edges[k];
  p.translate(-x, -y);
  if (line) { p.beginPath(); for (let i = 0; i < line.length; i += 2) p.lineTo(line[i], line[i + 1]); p.closePath(); p.clip(); }
  p.drawImage(IMG.units, 0, 0);
  return (TILES[k] = c);
}
// Draws frame k with its feet at (x, y), h logical pixels tall. False when the art is not loaded.
function sprite(k, x, y, h, dir = 1, filter = "") {
  if (!IMG.units) return false;
  const royal = k >= 13 && k <= 22 && IMG.boss;
  let src, sx = 0, sy = 0, sw, sh;
  if (royal) { [sx, sy, sw, sh] = ART.royal[k - 13]; src = IMG.boss; } else { src = unitTile(k); sw = src.width; sh = src.height; }
  const wd = (sw * h) / sh;
  ctx.save();
  ctx.fillStyle = "rgba(0,0,0,.35)"; ctx.beginPath(); ctx.ellipse(x, y, wd * 0.3, Math.max(1.5, h * 0.07), 0, 0, 7); ctx.fill();
  ctx.imageSmoothingEnabled = true; if (filter) ctx.filter = filter;
  ctx.translate(x, y); ctx.scale(royal ? -dir : dir, 1);
  ctx.drawImage(src, sx, sy, sw, sh, -wd / 2, -h, wd, h);
  ctx.restore();
  return true;
}
const FIELD = [2, 0, 1, 2, 3, 1, 2, 1, 2, 3], FIELD_HUE = [-12, 0, 0, -18, 0, 12, 0, 150, -25, 40];
function field(map, cx, cy) {
  if (!IMG.fields) return false;
  const i = (map.pack.map - 1) % 10, cell = FIELD[i], pic = IMG.fields, w = pic.width / 2, h = pic.height / 2;
  ctx.save(); ctx.imageSmoothingEnabled = true; ctx.filter = `hue-rotate(${FIELD_HUE[i]}deg) brightness(.92)`;
  ctx.drawImage(pic, (cell % 2) * w + 4, Math.floor(cell / 2) * h + 4, w - 8, h - 8, -cx, -cy, A.W * T, A.H * T);
  ctx.restore();
  return true;
}

// ---------- the painted field, drawn the way Avalon-17's backdrop() draws its arenas
// Each screen-sized quadrant holds the whole painting of the chapter's field, mirrored at the seams,
// tinted per chapter and stage, with rune circles, glints and painted rocks, walls and trees.
const BS = 4, HOUSE = ["#72de88", "#9cb5ce", "#67e0f9", "#ff8144", "#a29cff", "#ffcc63", "#ff5068", "#7af1ce", "#c4ee48", "#d791ff", "#ffb35c"];
let BG = null;
function seeded(n) { let s = (n >>> 0) || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function backdrop(map) {
  if (!IMG.fields) return null;
  const ch = map.pack.map, beat = map.beat || 1, R = seeded(A.hash(map.pack.name) + map.stage * 977);
  const MW = A.W * T * BS, MH = A.H * T * BS, c = document.createElement("canvas"); c.width = MW; c.height = MH;
  const g = c.getContext("2d"), pic = IMG.fields, w = pic.width / 2, h = pic.height / 2;
  let cell = [0, 0, 1, 2, 1, 2, 1, 2, 3, 2, 3][ch] ?? FIELD[(ch - 1) % 10];
  if (map.kind === "boss") cell = [0, 0, 1, 3, 1, 2, 1, 2, 3, 2, 3][ch] ?? 3;
  const crop = 4 + (beat % 4) * 3, src = document.createElement("canvas"); src.width = w; src.height = h;
  const p = src.getContext("2d");
  p.filter = `hue-rotate(${([0, -8, 12, 20, 27, -10, -22, 4, 14, -17, 0][ch] || 0) + (beat - 5) * 2}deg) brightness(.89)`;
  p.drawImage(pic, (cell % 2) * w + crop, Math.floor(cell / 2) * h + crop, w - 2 * crop, h - 2 * crop, 0, 0, w, h);
  // quadrants a screen wide (320 x 224), mirrored so the paving runs on across the seams
  const QW = MW / 2, QH = MH / 2, flip = beat % 4;
  for (let row = 0; row < 2; row++) for (let col = 0; col < 2; col++) {
    const fx = (col + (flip & 1)) % 2 ? -1 : 1, fy = (row + (flip >> 1)) % 2 ? -1 : 1;
    g.save(); g.translate(col * QW + (fx < 0 ? QW : 0), row * QH + (fy < 0 ? QH : 0)); g.scale(fx, fy);
    g.drawImage(src, 0, 0, w, h, 0, 0, QW, QH); g.restore();
  }
  // soft seams
  g.save(); g.globalAlpha = 0.35; g.filter = "blur(18px)"; g.drawImage(c, QW - 40, 0, 80, MH, QW - 40, 0, 80, MH); g.drawImage(c, 0, QH - 40, MW, 80, 0, QH - 40, MW, 80); g.restore();
  // the worn road from start to exit
  if (map.keep) {
    g.save(); g.fillStyle = "rgba(120,96,64,.22)"; g.filter = "blur(10px)";
    for (let y = 1; y < A.H - 1; y++) for (let x = 1; x < A.W - 1; x++) if (map.keep[y * A.W + x] && !(map.kind === "story" && x <= A.CAMP_W)) g.fillRect(x * T * BS, y * T * BS, T * BS, T * BS);
    g.restore();
  }
  // rune circles and glow, as on the old courtyards
  for (let q = 0; q < 4; q++) {
    const a = (0.2 + R() * 0.6 + (q % 2)) * QW, b = (0.25 + R() * 0.5 + (q >> 1)) * QH, tone = HOUSE[(ch + q + beat) % 11];
    const glow = g.createRadialGradient(a, b, 0, a, b, 520); glow.addColorStop(0, tone + "2a"); glow.addColorStop(1, tone + "00");
    g.fillStyle = glow; g.fillRect(a - 520, b - 520, 1040, 1040);
    if (map.keep && map.keep[Math.floor(b / T / BS) * A.W + Math.floor(a / T / BS)]) continue;
    g.save(); g.translate(a, b); g.scale(1, 0.62); g.rotate(R() * 6.28); g.strokeStyle = "#cfd79955"; g.lineWidth = 3;
    for (const r of [94, 106]) { g.beginPath(); g.arc(0, 0, r, 0, 6.29); g.stroke(); }
    for (let j = 0; j < 30; j++) { g.rotate(6.2832 / 30); g.fillStyle = tone + "88"; const z = j % 5 === 0 ? 9 : 4; g.beginPath(); g.moveTo(0, 100 - z); g.lineTo(z, 100); g.lineTo(0, 100 + z); g.lineTo(-z, 100); g.fill(); }
    g.restore();
  }
  for (let i = 0; i < 520; i++) { g.fillStyle = i % 2 ? "#d1e8c62f" : "#020b225b"; g.fillRect(R() * MW, R() * MH, 4 + 10 * R(), 3 + 4 * R()); }
  // parapet around the field, the old outer walls
  const wallTone = `hsl(${palette(map.pack).hue} 12% 22%)`;
  for (let y = 0; y < A.H; y++) for (let x = 0; x < A.W; x++) {
    if (!(x === 0 || y === 0 || x === A.W - 1 || y === A.H - 1)) continue;
    if (x === map.gate.x && y >= map.gate.y0 && y <= map.gate.y1) continue;
    slab(g, (x + 0.5) * T * BS, (y + 1) * T * BS, T * BS * 0.55, wallTone, R);
  }
  // obstacles, back to front
  const order = map.props.slice().sort((a, b) => a.y - b.y || a.x - b.x);
  for (const pr of order) paintProp(g, pr, map, R);
  return c;
}
function slab(g, x, y, r, tone, R) {
  g.fillStyle = "#07081970"; g.beginPath(); g.ellipse(x, y + 5, r + 11, r * 0.5, 0, 0, 6.29); g.fill();
  for (let i = 0; i < 3; i++) {
    const a = r - i * 4; g.fillStyle = "#1a2434"; g.fillRect(x - a, y - 14 - i * 16, a * 2, 18);
    g.fillStyle = tone; g.fillRect(x - a, y - 18 - i * 16, a * 2, 6); g.fillStyle = "#bfb48766"; g.fillRect(x - a * 0.76, y - 18 - i * 16, a * 1.25, 2);
  }
  g.fillStyle = "#324a4399"; for (let j = 0; j < 6; j++) g.fillRect(x - r + 2 * R() * r, y - 40 * R(), 6, 6);
}
function paintProp(g, pr, map, R) {
  const k = pr.kind, grp = groupOf(k), X = (pr.x + 0.5) * T * BS, Y = (pr.y + 1) * T * BS, U = T * BS, hue = palette(map.pack).hue;
  g.save();
  g.fillStyle = "rgba(4,8,20,.45)"; g.beginPath(); g.ellipse(X + 6, Y - 4, U * 0.62, U * 0.24, 0, 0, 6.29); g.fill();
  if (grp === "plant") {
    const dead = /dead|ash|stump|log|burnt/.test(k), small = /fern|reed|flower|mushroom/.test(k), s = small ? 0.55 : 1 + R() * 0.25;
    g.fillStyle = "#3b2618"; g.fillRect(X - 5 * s, Y - U * 0.9 * s, 10 * s, U * 0.9 * s);
    if (dead) { g.strokeStyle = "#4b3a30"; g.lineWidth = 6; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(X, Y - U * 0.7); g.lineTo(X + (R() - 0.5) * U * 1.4, Y - U * (1.1 + R() * 0.5)); g.stroke(); } }
    else {
      const leaf = (hue + 95 + (A.hash(k) % 40)) % 360;
      for (const [dx, dy, r, l] of [[-0.32, -0.95, 0.5, 18], [0.3, -1.0, 0.48, 22], [0, -1.35, 0.55, 28], [0, -1.05, 0.36, 36]]) {
        const cx2 = X + dx * U * s, cy2 = Y + dy * U * s, rr = r * U * s, grd = g.createRadialGradient(cx2 - rr * 0.3, cy2 - rr * 0.4, rr * 0.1, cx2, cy2, rr);
        grd.addColorStop(0, `hsl(${leaf} 45% ${l + 14}%)`); grd.addColorStop(1, `hsl(${leaf} 50% ${l - 8}%)`);
        g.fillStyle = grd; g.beginPath(); g.arc(cx2, cy2, rr, 0, 6.29); g.fill();
      }
      if (/apple|silver|flower|blossom/.test(k)) for (let i = 0; i < 6; i++) { g.fillStyle = /silver/.test(k) ? "#e6eef5" : "#e0483e"; g.beginPath(); g.arc(X + (R() - 0.5) * U * s, Y - U * (0.9 + R() * 0.6) * s, 5, 0, 6.29); g.fill(); }
    }
  } else if (grp === "rock") {
    const tint = /crystal|ice|snow/.test(k) ? [200, 40, 78] : /obsidian|coal/.test(k) ? [270, 18, 18] : /bone|skull/.test(k) ? [45, 30, 82] : [hue, 8, 46];
    const rr = U * (0.5 + R() * 0.2), grd = g.createRadialGradient(X - rr * 0.35, Y - rr * 1.2, rr * 0.1, X, Y - rr * 0.7, rr * 1.1);
    grd.addColorStop(0, `hsl(${tint[0]} ${tint[1]}% ${tint[2] + 18}%)`); grd.addColorStop(1, `hsl(${tint[0]} ${tint[1]}% ${tint[2] - 20}%)`);
    g.fillStyle = grd; g.beginPath(); g.moveTo(X - rr, Y - 4);
    for (let i = 0; i <= 6; i++) { const a = Math.PI + (i / 6) * Math.PI; g.lineTo(X + Math.cos(a) * rr * (0.85 + R() * 0.25), Y - 4 + Math.sin(a) * rr * (1.1 + R() * 0.3)); }
    g.closePath(); g.fill(); g.strokeStyle = "#0a0f1a88"; g.lineWidth = 3; g.stroke();
    g.fillStyle = "#ffffff30"; g.fillRect(X - rr * 0.4, Y - rr * 1.1, rr * 0.5, 4);
    if (!/crystal|ice|bone/.test(k)) { g.fillStyle = "#3f6a4a88"; for (let i = 0; i < 5; i++) g.fillRect(X - rr * 0.6 + R() * rr * 1.2, Y - rr * (0.3 + R() * 0.7), 7, 5); }
  } else if (grp === "wall") {
    slab(g, X, Y, U * 0.55, /wood|fence|palisade|plank/.test(k) ? "#6e4b2e" : `hsl(${hue} 10% 44%)`, R);
  } else if (grp === "pool") {
    const col = /lava/.test(k) ? ["#ffb04a", "#b0300f"] : /mud|bog/.test(k) ? ["#7a6040", "#3a2a18"] : ["#7ac8e8", "#1f4f70"];
    const grd = g.createRadialGradient(X, Y - U * 0.4, 4, X, Y - U * 0.4, U * 0.8); grd.addColorStop(0, col[0]); grd.addColorStop(1, col[1]);
    g.fillStyle = grd; g.beginPath(); g.ellipse(X, Y - U * 0.4, U * 0.8, U * 0.45, 0, 0, 6.29); g.fill();
    g.strokeStyle = "#ffffff40"; g.lineWidth = 3; g.beginPath(); g.ellipse(X - 8, Y - U * 0.45, U * 0.35, U * 0.12, 0, 0, 6.29); g.stroke();
  } else if (grp === "building") {
    const body = `hsl(${hue} 18% 30%)`, roof = `hsl(${(hue + 15) % 360} 35% 22%)`;
    g.fillStyle = body; g.fillRect(X - U * 0.6, Y - U * 0.9, U * 1.2, U * 0.9);
    g.fillStyle = roof; g.beginPath(); g.moveTo(X - U * 0.75, Y - U * 0.85); g.lineTo(X, Y - U * 1.5); g.lineTo(X + U * 0.75, Y - U * 0.85); g.fill();
    g.fillStyle = /burnt|ruin|mine|crypt/.test(k) ? "#120c0a" : "#f2c46b"; g.fillRect(X - 8, Y - U * 0.5, 16, U * 0.5);
  } else {
    g.fillStyle = `hsl(${hue} 30% 32%)`; g.fillRect(X - U * 0.4, Y - U * 0.8, U * 0.8, U * 0.8);
    g.fillStyle = "#00000044"; g.fillRect(X - U * 0.4, Y - U * 0.3, U * 0.8, U * 0.3); g.fillStyle = "#ffffff33"; g.fillRect(X - U * 0.36, Y - U * 0.76, U * 0.72, 4);
  }
  g.restore();
}

// ---------- pixelfx: each effect draws into its own small frame, then onto the view
const live = new Map();
function fxOf(entry) {
  let f = live.get(entry);
  if (f) return f;
  const mod = P && P.FX[entry.name];
  if (!mod) return null;
  const size = mod.meta.size || [64, 64], origin = mod.meta.origin || [size[0] / 2, size[1] / 2];
  const frame = P.createFrame(size[0], size[1]);
  const inst = P.createFx(mod, { x: origin[0], y: origin[1], flip: !!entry.flip, seed: (entry.x * 7 + entry.y) | 0 });
  const can = document.createElement("canvas"); can.width = size[0]; can.height = size[1];
  const c2 = can.getContext("2d"), img = c2.createImageData(size[0], size[1]);
  f = { frame, inst, can, c2, img, origin, loop: !!mod.meta.loop };
  live.set(entry, f);
  return f;
}
function drawFx(entry, dt, cx, cy, scale = 1) {
  const f = fxOf(entry);
  if (!f) return false;
  f.inst.update(dt);
  if (f.loop && entry.once !== false && f.inst.t > 0.7) f.inst.stop();
  P.clearFrame(f.frame); f.inst.draw(f.frame); P.composite(f.frame, f.img.data, null);
  f.c2.putImageData(f.img, 0, 0);
  ctx.drawImage(f.can, Math.round(entry.x - cx - f.origin[0] * scale), Math.round(entry.y - cy - f.origin[1] * scale), f.can.width * scale, f.can.height * scale);
  return !f.inst.done();
}

// ---------- the land
function palette(pack) {
  const h = A.hash(pack.name), hue = (h % 360), sat = 18 + (h >> 9) % 20;
  return { ground: `hsl(${hue} ${sat}% 24%)`, ground2: `hsl(${hue} ${sat}% 20%)`, camp: `hsl(${(hue + 30) % 360} 25% 30%)`, road: `hsl(${hue} 12% 34%)`, wall: `hsl(${hue} 10% 14%)`, hue };
}
const PROP_GROUP = [
  [/house|chapel|tent|tower|crypt|mine|ruin|furnace/, "building"],
  [/tree|oak|willow|yew|ash|apple|fern|reed|flower|mushroom|stump|log/, "plant"],
  [/rock|stone|cairn|obsidian|ore|rubble|crystal|snow|bone|skull/, "rock"],
  [/pool|stream|lake|lava|mud|vent|gate/, "pool"],
  [/fence|wall|rail|rope|bridge|dock|beam/, "wall"],
];
const groupOf = (k) => (PROP_GROUP.find(([re]) => re.test(k)) || [0, "object"])[1];
function drawProp(p, cx, cy, pal) {
  const x = p.x * T - cx, y = p.y * T - cy, h = A.hash(p.kind), hue = (pal.hue + (h % 80) - 40 + 360) % 360, g = groupOf(p.kind);
  ctx.save(); ctx.translate(x, y);
  if (g === "building") {
    ctx.fillStyle = `hsl(${hue} 20% 26%)`; ctx.fillRect(1, 5, 14, 11);
    ctx.fillStyle = `hsl(${(hue + 10) % 360} 30% 18%)`; ctx.beginPath(); ctx.moveTo(-1, 6); ctx.lineTo(8, -2); ctx.lineTo(17, 6); ctx.fill();
    ctx.fillStyle = /burnt|ruin|mine|crypt/.test(p.kind) ? "#120c0a" : "#f2c46b"; ctx.fillRect(6, 10, 4, 6);
  } else if (g === "plant") {
    const dead = /dead|ash|stump|log/.test(p.kind);
    ctx.fillStyle = "#4a3426"; ctx.fillRect(7, 9, 3, 7);
    ctx.fillStyle = dead ? `hsl(${hue} 8% 34%)` : `hsl(${(hue + 100) % 360} 38% 32%)`;
    ctx.beginPath(); ctx.arc(8, 6, /fern|reed|flower|mushroom/.test(p.kind) ? 4 : 7, 0, 7); ctx.fill();
    if (/apple|silver|flower/.test(p.kind)) { ctx.fillStyle = /silver/.test(p.kind) ? "#e6eef5" : "#d8423a"; ctx.fillRect(5, 5, 2, 2); ctx.fillRect(10, 3, 2, 2); ctx.fillRect(9, 8, 2, 2); }
  } else if (g === "rock") {
    ctx.fillStyle = /crystal|ice|snow/.test(p.kind) ? "#bfe4f2" : /obsidian/.test(p.kind) ? "#211a2b" : /bone|skull/.test(p.kind) ? "#e8e0c8" : `hsl(${hue} 6% 46%)`;
    ctx.beginPath(); ctx.moveTo(2, 15); ctx.lineTo(4, 6); ctx.lineTo(9, 3); ctx.lineTo(14, 7); ctx.lineTo(15, 15); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,.18)"; ctx.fillRect(6, 6, 3, 2);
  } else if (g === "pool") {
    ctx.fillStyle = /lava/.test(p.kind) ? "#e0561f" : /mud/.test(p.kind) ? "#4b3a26" : /gate|mist/.test(p.kind) ? "rgba(220,230,240,.5)" : "#3a6f8f";
    ctx.beginPath(); ctx.ellipse(8, 9, 8, 5, 0, 0, 7); ctx.fill();
    ctx.fillStyle = "rgba(255,255,255,.25)"; ctx.fillRect(4, 7, 4, 1);
  } else if (g === "wall") {
    ctx.fillStyle = /stone|wall/.test(p.kind) ? "#6b6660" : "#6e4b2e"; ctx.fillRect(0, 7, 16, 6);
    ctx.fillStyle = "rgba(0,0,0,.3)"; for (let i = 0; i < 16; i += 5) ctx.fillRect(i, 7, 1, 6);
  } else {
    ctx.fillStyle = `hsl(${hue} 30% 38%)`; ctx.fillRect(3, 5, 10, 10);
    ctx.fillStyle = "rgba(0,0,0,.28)"; ctx.fillRect(3, 11, 10, 4);
    ctx.fillStyle = "rgba(255,255,255,.2)"; ctx.fillRect(4, 6, 8, 1);
  }
  ctx.restore();
}
function drawBody(b, cx, cy, color, r, t) {
  const x = Math.round(b.x - cx), y = Math.round(b.y - cy), bob = Math.sin(t * 6 + b.x) * 1;
  ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.beginPath(); ctx.ellipse(x, y + r - 1, r, r / 3, 0, 0, 7); ctx.fill();
  ctx.fillStyle = color; ctx.beginPath(); ctx.arc(x, y + bob, r, 0, 7); ctx.fill();
  ctx.fillStyle = "#fff"; ctx.fillRect(x - 3, y - 2 + bob, 2, 2); ctx.fillRect(x + 1, y - 2 + bob, 2, 2);
}
function drawPerson(n, cx, cy, coat, t) {
  const x = Math.round(n.x - cx), y = Math.round(n.y - cy);
  ctx.fillStyle = "rgba(0,0,0,.3)"; ctx.fillRect(x - 4, y + 6, 8, 2);
  ctx.fillStyle = coat; ctx.fillRect(x - 3, y - 2, 6, 8);
  ctx.fillStyle = "#e9c6a0"; ctx.fillRect(x - 2, y - 7, 4, 5);
  if (n.hurt) { ctx.fillStyle = "#c33"; ctx.fillRect(x - 3, y, 6, 1); }
}

let last = 0, keys = {}, pressed = {};
addEventListener("keydown", (e) => { const k = e.key.toLowerCase(); if (!keys[k]) pressed[k] = true; keys[k] = true; if ([" ", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) e.preventDefault(); });
addEventListener("keyup", (e) => { keys[e.key.toLowerCase()] = false; });
const hit = (k) => { const v = pressed[k]; pressed[k] = false; return v; };

function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
  if (world) step(dt);
  requestAnimationFrame(frame);
}
function step(dt) {
  const w = world, p = w.player;
  if (w.scene === "play" && !dialog) {
    const input = { x: (keys.d || keys.arrowright ? 1 : 0) - (keys.a || keys.arrowleft ? 1 : 0), y: (keys.s || keys.arrowdown ? 1 : 0) - (keys.w || keys.arrowup ? 1 : 0),
      attack: hit("j") || hit(" "), dash: hit("k") || hit("shift"), potion: hit("q") };
    A.tick(w, input, dt);
    if (hit("e")) { const n = A.nearNpc(w); if (n) openDialog(n); }
  } else if (dialog) {
    if (hit("e") || hit("enter") || hit(" ")) nextLine();
    if (hit("escape")) closeDialog();
    if (dialog && dialog.service) { for (const [k, act] of [["1", dialog.a1], ["2", dialog.a2]]) if (act && hit(k)) { A.interact(w, dialog.npc, act); store(); showService(dialog.npc); } }
  } else if (w.scene === "dead" && hit("r")) { A.respawn(w); store(); }
  else if ((w.scene === "legend" || w.scene === "cleared") && w.time - legendAt > 1 && (hit("enter") || hit("e"))) { goNext(); }
  if ((w.scene === "legend" || w.scene === "cleared") && !legendAt) { legendAt = w.time; store(); showLegend(); }
  draw(dt); hud();
}

function draw(dt) {
  const w = world, map = w.map, p = w.player, pal = palette(map.pack), t = w.time;
  L17E.age = t * 1000;
  const cx = Math.round(Math.max(0, Math.min(A.W * T - VW, p.x - VW / 2))), cy = Math.round(Math.max(0, Math.min(A.H * T - VH, p.y - VH / 2)));
  ctx.setTransform(S, 0, 0, S, 0, 0); ctx.imageSmoothingEnabled = false;
  if (IMG.fields && (!BG || BG.map !== map)) BG = { map, pic: backdrop(map) };
  const bg = BG && BG.map === map && BG.pic;
  const painted = bg ? true : field(map, cx, cy);
  if (bg) { ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(bg, cx * BS, cy * BS, VW * BS, VH * BS, 0, 0, VW, VH); ctx.restore(); }
  if (!painted) { ctx.fillStyle = pal.ground; ctx.fillRect(0, 0, VW, VH); }
  ctx.globalAlpha = painted ? 0.4 : 1;
  for (let ty = Math.floor(cy / T); ty <= (cy + VH) / T; ty++) for (let tx = Math.floor(cx / T); tx <= (cx + VW) / T; tx++) {
    const x = tx * T - cx, y = ty * T - cy, h = A.hash(tx + "," + ty);
    if (map.kind === "story" && tx <= A.CAMP_W && ty > 4 && ty < A.H - 4) { ctx.globalAlpha = bg ? 0.18 : ctx.globalAlpha; ctx.fillStyle = pal.camp; ctx.fillRect(x, y, T, T); }
    else if (!painted && h % 5 === 0) { ctx.fillStyle = pal.ground2; ctx.fillRect(x + (h % 11), y + (h % 7), 3, 2); }
    ctx.globalAlpha = 1;
    if (!bg && (tx === 0 || ty === 0 || tx === A.W - 1 || ty === A.H - 1) && !(tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1)) { ctx.fillStyle = pal.wall; ctx.fillRect(x, y, T, T); }
    if (tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1 && !map.gate.open) { ctx.fillStyle = "#7a5a2e"; ctx.fillRect(x + 5, y, 6, T); }
    ctx.globalAlpha = painted ? 0.4 : 1;
  }
  ctx.globalAlpha = 1;
  if (!bg) for (const pr of map.props) if (pr.x * T > cx - T && pr.x * T < cx + VW && pr.y * T > cy - T && pr.y * T < cy + VH) drawProp(pr, cx, cy, pal);
  for (const n of map.npcs) {
    const art = { lead: [25, 22], chest: [24, 13], market: [3, 20, "hue-rotate(160deg)"], smith: [19, 20] }[n.id] || [0, 19, `hue-rotate(${(n.id.length * 97) % 360}deg) saturate(.6)`];
    if (!sprite(art[0], n.x - cx, n.y - cy + 6, art[1], n.x > p.x ? -1 : 1, art[2])) drawPerson(n, cx, cy, n.service ? "#8a6a3a" : n.id === "lead" ? "#5d3f6e" : "#3f5d4e", t);
    if (n.sign) { ctx.fillStyle = "#f4dca0"; ctx.font = "8px monospace"; ctx.fillText(ICON[n.sign] || "?", n.x - cx - 3, n.y - cy - 10); }
  }
  for (const z of map.hazards) { ctx.fillStyle = z.t < z.arm ? "rgba(255,80,40,.18)" : "rgba(255,120,40,.35)"; ctx.beginPath(); ctx.arc(z.x - cx, z.y - cy, z.r, 0, 7); ctx.fill(); }
  for (const m of map.mobs) {
    if (!m.alive || m.flags.under) continue;
    const hue = A.hash(m.name) % 360, r = m.minion ? 4 : 5 + (m.kind % 4);
    if (m.flags.hidden && Math.hypot(m.x - p.x, m.y - p.y) > 40) { ctx.globalAlpha = 0.25; }
    const look = (map.pack.monsters[m.kind] || {}).sprite, bob = Math.sin(t * 6 + m.x) * 0.6;
    if (look == null || !(rigged(m, look, m.x - cx, m.y - cy + r, m.minion ? 13 : 17 + (m.kind % 4) * 1.5, m.x > p.x ? -1 : 1, m.flags.shell ? "grayscale(1)" : "", { cast: m.cast > 0 ? m.cast : 0, skill: m.mech[0] }) || sprite(look, m.x - cx, m.y - cy + r + bob, m.minion ? 12 : 15 + (m.kind % 4) * 1.5, m.x > p.x ? -1 : 1, m.flags.shell ? "grayscale(1)" : m.cast > 0 ? "brightness(1.6)" : "")))
      drawBody(m, cx, cy, m.flags.shell ? "#9aa" : `hsl(${hue} 45% ${m.cast > 0 ? 70 : 48}%)`, r, t);
    ctx.globalAlpha = 1;
    if (m.flags.shield) { ctx.strokeStyle = "#cde"; ctx.strokeRect(m.x - cx - r - 2, m.y - cy - r - 2, 2 * r + 4, 2 * r + 4); }
    if (m.hp < m.hpMax) { ctx.fillStyle = "#300"; ctx.fillRect(m.x - cx - 6, m.y - cy - r - 5, 12, 2); ctx.fillStyle = "#e33"; ctx.fillRect(m.x - cx - 6, m.y - cy - r - 5, 12 * Math.max(0, m.hp / m.hpMax), 2); }
    m.cast = (m.cast || 0) - dt;
  }
  const b = map.boss;
  if (b.alive) { if (!rigged(b, map.pack.bossSprite || 20, b.x - cx, b.y - cy + 12, 42, b.x > p.x ? -1 : 1, b.phase > 1 ? `saturate(${1 + b.phase * 0.3})` : "", { boss: true, cast: b.cast > 0 ? b.cast : 0 }) && !sprite(map.pack.bossSprite || 20, b.x - cx, b.y - cy + 12, 40, b.x > p.x ? -1 : 1, b.phase > 1 ? `saturate(${1 + b.phase * 0.3}) brightness(${1 + (b.phase - 1) * 0.12})` : "")) drawBody(b, cx, cy, `hsl(${A.hash(b.name) % 360} 50% ${30 + b.phase * 8}%)`, 11, t); ctx.fillStyle = "#f0c44c"; ctx.fillRect(b.x - cx - 6, b.y - cy - 32, 12, 3); }
  for (const s of map.shots) { ctx.fillStyle = "#ffd27a"; ctx.fillRect(s.x - cx - 1, s.y - cy - 1, 3, 3); }
  // Cai
  const blink = p.inv > 0 && Math.floor(t * 20) % 2;
  if (!blink && !rigged(p, 0, p.x - cx, p.y - cy + 7, 22, p.face.x < 0 ? -1 : 1, p.statuses.freeze ? "hue-rotate(180deg) brightness(1.3)" : "", { swing: p.swing > 0, dash: p.dash > 0 }) && !sprite(0, p.x - cx, p.y - cy + 7, 21, p.face.x < 0 ? -1 : 1, p.statuses.freeze ? "hue-rotate(180deg) brightness(1.3)" : "")) drawPerson(p, cx, cy, p.statuses.freeze ? "#9cd" : "#2f5f9e", t);
  if (p.swing > 0) { ctx.strokeStyle = "#f6f0d8"; ctx.beginPath(); ctx.arc(p.x - cx + p.face.x * 8, p.y - cy + p.face.y * 8, 10, Math.atan2(p.face.y, p.face.x) - 1, Math.atan2(p.face.y, p.face.x) + 1); ctx.stroke(); }
  if (p.marked) { ctx.fillStyle = "#f33"; ctx.fillText("!", p.x - cx - 1, p.y - cy - 12); }
  // effects from the packs
  for (const f of map.fx) { if (!drawFx(f, dt, cx, cy)) f.t = 9; }
  for (const k of live.keys()) if (!map.fx.includes(k) && !k.ambient) live.delete(k);
  ambience(dt, cx, cy);
  if (p.statuses.blind) { const g = ctx.createRadialGradient(p.x - cx, p.y - cy, 20, p.x - cx, p.y - cy, 90); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.95)"); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH); }
}
let amb = null;
function ambience(dt, cx, cy) {
  const a = world.map.pack.ambience;
  if (!a) return;
  if (!amb || amb.map !== world.map) {
    amb = { map: world.map, weather: { name: a.weather, x: 160, y: 90, ambient: true, once: false }, critters: [0, 1, 2].map((i) => ({ name: a.critter, x: (9 + i * 9) * T, y: (4 + i * 8) * T, ambient: true, once: false })) };
  }
  for (const c of amb.critters) if (Math.abs(c.x - cx - 160) < 260 && Math.abs(c.y - cy - 90) < 160) drawFx(c, dt, cx, cy, 0.5);
  const wf = fxOf(amb.weather);
  if (wf) { amb.weather.x = cx + wf.origin[0]; amb.weather.y = cy + wf.origin[1]; ctx.globalAlpha = 0.5; drawFx(amb.weather, dt, cx, cy); ctx.globalAlpha = 1; }
}

// ---------- the words: HUD, dialogue, legend
function hud() {
  const w = world, g = w.game, p = w.player, s = A.playerStats(g), pk = w.map.pack;
  $("hp").style.width = Math.max(0, (100 * p.hp) / p.hpMax) + "%";
  $("stats").textContent = `Cấp ${g.level} · Vũ khí +${g.weapon} · ${g.gold} vàng · ${g.potions} bình máu`;
  const q = pk.quests || {}, step = A.questStep(w), lines = [q.q1, q.q2, q.q3, q.q4];
  const mk = w.map.kind, count = ` (${w.map.kills}/${w.map.target})`;
  $("quest").textContent = step === 4 ? (mk === "boss" ? "Đã hạ trùm." : "Ải đã hoàn thành.")
    : mk === "boss" ? lines[3] || `Hạ ${pk.boss}.`
    : step === 2 ? (mk === "story" ? lines[2] || "Hạ quái để mở đường." : `Hạ quái để mở lối ra`) + count
    : step === 3 ? "Lối ra phía đông đã mở: đi tới cổng bên phải."
    : lines[step] || "";
  $("status").textContent = Object.keys(p.statuses).map((k) => STATUS_VI[k] || k).join(" · ");
  $("place").textContent = `Hồi ${pk.map} · Ải ${w.map.beat}/10 · ${pk.name}` + (w.map.kind === "boss" ? " · Trận trùm" : w.map.kind === "story" ? " · Làng" : " · Bãi săn");
  const n = w.scene === "play" && !dialog ? A.nearNpc(w) : null;
  $("hint").textContent = n ? `E: ${n.name}` : w.scene === "dead" ? "Cai gục ngã. R: về trại (mất nửa số vàng mang theo)" : w.toast || "";
  if (w.toast && !w.toastAt) w.toastAt = w.time; if (w.toastAt && w.time - w.toastAt > 3) { w.toast = ""; w.toastAt = 0; }
  const b = w.map.boss;
  $("boss").hidden = !(w.map.gate.open && b.alive && Math.hypot(b.x - p.x, b.y - p.y) < 200);
  $("bosshp").style.width = Math.max(0, (100 * b.hp) / b.hpMax) + "%"; $("bossname").textContent = b.name + " · giai đoạn " + b.phase + "/" + b.phases;
}
function openDialog(npc) {
  const r = A.interact(world, npc);
  if (r && r.kind === "talk") { dialog = { npc, lines: r.lines, i: 0 }; showLine(); }
  else if (r) { dialog = { npc, service: r.kind }; showService(npc); }
}
function showLine() { $("dlg").hidden = false; $("dlgname").textContent = dialog.npc.name; $("dlgtext").textContent = dialog.lines[dialog.i] || ""; $("dlgopts").textContent = "E: tiếp"; }
function nextLine() { if (!dialog) return; if (dialog.service) return closeDialog(); dialog.i++; if (dialog.i >= dialog.lines.length) closeDialog(); else showLine(); }
function closeDialog() { dialog = null; $("dlg").hidden = true; }
function showService(npc) {
  const r = A.interact(world, npc), g = world.game;
  $("dlg").hidden = false; $("dlgname").textContent = npc.name;
  if (r.kind === "chest") { $("dlgtext").textContent = `Rương giữ an toàn ${r.chest.gold} vàng và ${r.chest.potions} bình máu. Đồ trong rương không mất khi Cai gục ngã.`; $("dlgopts").textContent = "1: cất hết · 2: lấy hết · E: đóng"; dialog.a1 = "deposit"; dialog.a2 = "withdraw"; }
  if (r.kind === "market") { $("dlgtext").textContent = `Bình máu giá ${r.price} vàng. Cai có ${r.gold} vàng, ${r.potions} bình.`; $("dlgopts").textContent = "1: mua một bình · E: đóng"; dialog.a1 = "buy"; dialog.a2 = null; }
  if (r.kind === "smith") { $("dlgtext").textContent = g.weapon >= 10 ? "Vũ khí đã rèn tới bậc cao nhất." : `Rèn vũ khí lên +${r.weapon + 1}: ${r.cost} vàng. Sức đánh hiện tại ${r.attack}.`; $("dlgopts").textContent = "1: rèn · E: đóng"; dialog.a1 = "upgrade"; dialog.a2 = null; }
}
function showLegend() {
  const pk = world.map.pack, map = world.map;
  $("legend").hidden = false;
  if (map.kind !== "boss") {
    const nb = map.beat + 1;
    $("legtitle").textContent = `Ải ${map.beat} hoàn thành.`;
    $("legtext").textContent = nb === 10 ? `Phía trước là nơi ${pk.boss} chờ.` : `Bãi săn tiếp theo của ${pk.name} đang chờ (ải ${nb}/10).`;
    $("legnext").textContent = "Enter: đi tiếp";
    return;
  }
  const next = PACKS.find((x) => x.map === pk.map + 1);
  $("legtitle").textContent = `Hạ ${pk.boss}. Bên đống lửa, đoàn lữ khách kể:`;
  $("legtext").textContent = pk.legend || "";
  $("legnext").textContent = next ? `Enter: lên đường tới ${next.name}` : `Đường tới ${pk.next || "Avalon"} đang được đội Studio 19 làm. Enter: về bản đồ.`;
}
function goNext() {
  $("legend").hidden = true; legendAt = 0;
  const n = world.map.stage + 1;
  if (PACKS.find((x) => x.map === A.chapterOf(n))) start(n); else menu();
}
function start(n) { closeDialog(); live.clear(); amb = null; world = A.startMap(game, n); $("menu").hidden = true; store(); }
function menu() {
  world = null; $("menu").hidden = false; const list = $("maps"); list.textContent = "";
  for (const pk of PACKS.slice().sort((a, b) => a.map - b.map)) {
    const row = document.createElement("div"), title = document.createElement("div");
    row.className = "chapter"; title.textContent = `Hồi ${pk.map}: ${pk.name}`; row.appendChild(title);
    const beats = document.createElement("div"); beats.className = "beats";
    for (let b = 1; b <= A.STAGES; b++) {
      const s = (pk.map - 1) * A.STAGES + b, open = s <= game.unlocked, btn = document.createElement("button");
      btn.textContent = (b === 1 ? "Làng" : b === A.STAGES ? "Trùm" : "Ải " + b) + (game.cleared.includes(s) ? " ✓" : "");
      btn.title = "Map " + s + "/100"; btn.disabled = !open; btn.onclick = () => start(s); beats.appendChild(btn);
    }
    row.appendChild(beats); list.appendChild(row);
  }
  if (!PACKS.length) list.textContent = "Chưa có hồi nào qua nghiệm thu. Chạy Studio 19 (--story) để đội làm map.";
}
window.Avalon19View = { start, menu, get world() { return world; }, game };
menu();
// Preview link for screenshots: Avalon-Cot-truyen.html#play=12&at=24 opens map 12 (chapter 2, stage 2) with Cai at tile column 24.
const q = /play=(\d+)(?:&at=(\d+))?/.exec(location.hash);
if (q && PACKS.some((pk) => pk.map === A.chapterOf(+q[1]))) { start(+q[1]); if (q[2]) { world.player.x = +q[2] * T; world.player.y = 13 * T; } }
requestAnimationFrame(frame);
})();
