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
// a damaged save must not lock the game: every field is checked, a bad one starts over
function mended(s) {
  if (!s || typeof s !== "object" || Array.isArray(s)) return null;
  const n = (v, d, lo, hi) => typeof v === "number" && isFinite(v) ? Math.max(lo, Math.min(hi, Math.floor(v))) : d, c = s.chest && typeof s.chest === "object" ? s.chest : {};
  return { gold: n(s.gold, 20, 0, 1e7), potions: n(s.potions, 1, 0, 9999), weapon: n(s.weapon, 1, 1, 10), level: n(s.level, 1, 1, 200), xp: n(s.xp, 0, 0, 1e5), unlocked: n(s.unlocked, 1, 1, 101), stages: s.stages,
    chest: { gold: n(c.gold, 0, 0, 1e7), potions: n(c.potions, 0, 0, 9999) }, cleared: Array.isArray(s.cleared) ? s.cleared.filter((k) => Number.isInteger(k) && k >= 1 && k <= 100) : [] };
}
save = mended(save);
const game = A.newGame(PACKS, save && { gold: save.gold, chest: save.chest, potions: save.potions, weapon: save.weapon, level: save.level, xp: save.xp, cleared: save.cleared || [], unlocked: save.unlocked || 1, stages: save.stages }, window.AVALON19_WORLD);
let world = null, dialog = null, legendAt = 0;
function store() { try { const { packs, ...rest } = game; localStorage.setItem(SAVE, JSON.stringify(rest)); } catch (e) {} }

// ---------- Avalon-17 painted art (units.png, boss.png, fields.png, cover.png)
const ART = window.AVALON_ART, IMG = {}, TILES = {}, KEN = window.AVALON19_KENNEY || null;
if (KEN) { const i = new Image(); i.onload = () => { IMG.kenney = i; BG = null; }; i.src = KEN.src; }
// draw a Kenney sprite standing on (x, y) in backdrop pixels, each source pixel px wide, tinted for the chapter
const KTINT = {};
function kDraw(g, name, x, y, px, filter, flip) {
  const sp = KEN && IMG.kenney && KEN.sprites[name]; if (!sp) return false;
  const t = KEN.tile, w = sp[0].length * t * px, h = sp.length * t * px;
  // tinted once on its own small canvas: a filter on the map-sized canvas costs a map-sized layer for every tile
  const key = name + "|" + (filter || ""); let own = KTINT[key];
  if (!own) {
    own = KTINT[key] = document.createElement("canvas"); own.width = sp[0].length * t; own.height = sp.length * t;
    const o = own.getContext("2d"); o.imageSmoothingEnabled = false; if (filter) o.filter = filter;
    sp.forEach((row, r) => row.forEach((i, c) => o.drawImage(IMG.kenney, (i % KEN.cols) * t, Math.floor(i / KEN.cols) * t, t, t, c * t, r * t, t, t)));
  }
  g.save(); g.imageSmoothingEnabled = false;
  g.translate(Math.round(x), Math.round(y)); if (flip) g.scale(-1, 1);
  g.drawImage(own, -w / 2, -h, w, h);
  g.restore(); return true;
}
const TINT = { cracks: "sepia(.45) brightness(.78) saturate(.8)", stream: "", swamp: "saturate(.6) hue-rotate(25deg) brightness(.82)", rails: "sepia(.3) brightness(.86)",
  graves: "saturate(.45) brightness(.78)", river: "saturate(.65) brightness(.8)", ramparts: "saturate(.6) brightness(.86)", ice: "saturate(.5) brightness(1.15) hue-rotate(-12deg)",
  lava: "brightness(.62) sepia(.55) hue-rotate(-18deg) saturate(1.5)", lake: "saturate(.85) brightness(1.06)" };
// ChatGPT-painted backgrounds, one per stage (story19/bg, embedded by game19.py)
const BGART = window.AVALON19_BG || null, BGPIC = {};
function bgPic(stage) {
  if (MADE[stage]) return madePic(stage);
  const name = BGART && BGART.have[stage]; if (!name) return null;
  let e = BGPIC[stage];
  if (!e) { e = BGPIC[stage] = { ok: false, done: false, img: new Image() }; e.img.onload = () => { e.ok = e.done = true; BG = null; }; e.img.onerror = () => { e.done = true; BG = null; }; e.img.src = name;
    const lop = LOP[stage]; if (lop) for (const k of ["codes", "sails"]) if (lop[k]) { const i = new Image(); e.wait = (e.wait || 0) + 1; i.onload = i.onerror = () => { e.wait--; e[k] = i.width ? i : null; BG = null; }; i.src = lop[k]; } }
  return e;
}
const LOP = window.AVALON19_LOP || {};   // the painting taken apart by layer19.py

// each chapter's objects, drawn by the studio painter (art/, embedded by game19.py)
const OBJ = window.AVALON19_OBJ || null;
if (OBJ) { const i = new Image(); i.onload = () => { IMG.obj = i; BG = null; }; i.src = OBJ.src; }
// the animator's moving objects (art/anim.png): drawn every frame instead of into the still backdrop
const ANIM = window.AVALON19_ANIM || null; let CURMAP = null;
if (ANIM) { const i = new Image(); i.onload = () => { IMG.anim = i; BG = null; }; i.src = ANIM.src; }
function animFx(map, cx, cy, t, a) {
  if (!IMG.anim || !map.anim) return;
  {
    const [sx, sy, w, h, n, gap] = ANIM.clips[a.key], wd = w * a.h / h, X = a.x - cx, Y = a.y - cy;
    if (X < -wd || X > VW + wd || Y < -10 || Y - a.h > VH + 10) return;
    const k = Math.floor(t * 7 + a.phase) % (2 * n - 2), i = k < n ? k : 2 * n - 2 - k;
    ctx.save(); ctx.translate(Math.round(X), Math.round(Y)); if (a.flip) ctx.scale(-1, 1);
    ctx.drawImage(IMG.anim, sx + i * (w + gap), sy, w, h, -wd / 2, -a.h, wd, a.h); ctx.restore();
  }
}
function oDraw(g, ch, names, x, y, h, flip) {
  if (!IMG.obj) return false;
  const name = names.find((n) => OBJ.sprites[ch + "/" + n]); if (!name) return false;
  if (IMG.anim && CURMAP && ANIM.clips[ch + "/" + name]) { (CURMAP.anim = CURMAP.anim || []).push({ key: ch + "/" + name, x: x / BS, y: y / BS, h: h / BS, flip, phase: (x * 7 + y) % 13 }); return true; }
  const [sx, sy, sw, sh] = OBJ.sprites[ch + "/" + name], w = sw * h / sh;
  g.save(); g.translate(Math.round(x), Math.round(y)); if (flip) g.scale(-1, 1);
  g.drawImage(IMG.obj, sx, sy, sw, sh, -w / 2, -h, w, h); g.restore(); return true;
}
function oShade(g, x, y, w) { g.fillStyle = "rgba(4,8,20,.42)"; g.beginPath(); g.ellipse(x + 6, y - 3, w, w * 0.32, 0, 0, 6.29); g.fill(); }
// each chapter's music, written by the studio composer (story19/music, embedded by game19.py); M turns it off and on
const MUSIC = window.AVALON19_MUSIC || null, TUNE = { el: null, key: "", off: false };
// browsers refuse sound before the first key or click: wait for it instead of asking again every frame
let HEARD = false;
for (const ev of ["keydown", "pointerdown"]) addEventListener(ev, () => { HEARD = true; if (TN && TN.getContext().state !== "running") TN.start().catch(() => {}); });
function music(ch, kind) {
  if (!MUSIC || TUNE.off || !HEARD) return;
  const key = ch + "/" + kind, src = MUSIC.tracks[key] || MUSIC.tracks[ch + "/explore"];
  if (!src || TUNE.key === key) return;
  TUNE.key = key; if (TUNE.el) TUNE.el.pause();
  TUNE.el = new Audio(src); TUNE.el.loop = true; TUNE.el.volume = 0.45; TUNE.el.play().catch(() => {});
}
addEventListener("keydown", (e) => { if (e.code !== "KeyM" && e.key.toLowerCase() !== "m") return; TUNE.off = !TUNE.off; if (TUNE.off) { if (TUNE.el) TUNE.el.pause(); TUNE.key = ""; SFX.amb.forEach((a) => a.pause()); SFX.ambKey = ""; } });
// sounds of the place (story19/sound, from the team's moodist store) and effects synthesised with Tone.js
const SND = window.AVALON19_SOUND || null, TN = window.Tone || null, SFX = { amb: [], ambKey: "", kit: null, at: {}, last: null };
function landSound(feature) {
  if (!SND || TUNE.off || !HEARD || SFX.ambKey === feature) return;
  SFX.amb.forEach((a) => a.pause()); SFX.ambKey = feature;
  SFX.amb = (SND.places[feature] || []).map((n, i) => { const a = new Audio(SND.amb[n]); a.loop = true; a.volume = i ? 0.14 : 0.22; a.play().catch(() => {}); return a; });
}
function kit() {
  if (SFX.kit || !TN) return SFX.kit;
  const out = new TN.Volume(-14).toDestination(), hp = new TN.Filter(1800, "highpass").connect(out);
  SFX.kit = {
    swing: new TN.NoiseSynth({ noise: { type: "pink" }, envelope: { attack: 0.004, decay: 0.11, sustain: 0 } }).connect(hp),
    dash: new TN.NoiseSynth({ noise: { type: "brown" }, envelope: { attack: 0.01, decay: 0.2, sustain: 0 } }).connect(out),
    hit: new TN.MembraneSynth({ pitchDecay: 0.03, octaves: 4, envelope: { attack: 0.001, decay: 0.18, sustain: 0 } }).connect(out),
    tone: new TN.PolySynth(TN.Synth, { oscillator: { type: "triangle" }, envelope: { attack: 0.005, decay: 0.12, sustain: 0.1, release: 0.15 } }).connect(out),
    buzz: new TN.Synth({ oscillator: { type: "square" }, envelope: { attack: 0.002, decay: 0.2, sustain: 0, release: 0.05 } }).connect(out),
    boom: new TN.MembraneSynth({ pitchDecay: 0.2, octaves: 6, envelope: { attack: 0.001, decay: 0.9, sustain: 0 } }).connect(out),
  };
  return SFX.kit;
}
const REC = {};   // the studio's own recordings (sound/foley19.py), a few takes of each; Tone.js plays what is missing
if (SND && SND.fx && TN) for (const k in SND.fx) REC[k] = SND.fx[k].map(([db, url]) => {   // decoded here: the page may not fetch anything, not even a data: address
  const p = new TN.Player({ volume: db }).toDestination(), raw = Uint8Array.from(atob(url.slice(url.indexOf(",") + 1)), (c) => c.charCodeAt(0));
  TN.getContext().decodeAudioData(raw.buffer).then((b) => { p.buffer = new TN.ToneAudioBuffer(b); }).catch((e) => console.warn("sound", k, e)); return p; });
function recorded(name, now) {
  const ready = (REC[name] || []).filter((p) => p.loaded); if (!ready.length) return false;
  const p = ready[Math.floor(Math.random() * ready.length)]; p.playbackRate = 0.94 + Math.random() * 0.12; p.start(now); return true;
}
function sfx(name) {
  if (TUNE.off || !TN || TN.getContext().state !== "running") return;
  const now = TN.now(), k = kit(); if (!k || (SFX.at[name] || 0) > now - 0.06) return; SFX.at[name] = now;
  try {
    if (recorded(name, now)) return;
    if (name === "swing") k.swing.triggerAttackRelease(0.1, now);
    else if (name === "dash") k.dash.triggerAttackRelease(0.18, now);
    else if (name === "kill") k.hit.triggerAttackRelease("G1", 0.2, now);
    else if (name === "hurt") { k.buzz.triggerAttackRelease("A2", 0.08, now); k.buzz.frequency.rampTo("E2", 0.08, now); }
    else if (name === "coin") { k.tone.triggerAttackRelease("E6", 0.06, now); k.tone.triggerAttackRelease("B6", 0.12, now + 0.06); }
    else if (name === "potion") ["C5", "E5", "G5"].forEach((n, i) => k.tone.triggerAttackRelease(n, 0.09, now + i * 0.07));
    else if (name === "level") ["C5", "E5", "G5", "C6"].forEach((n, i) => k.tone.triggerAttackRelease(n, 0.14, now + i * 0.09));
    else if (name === "boss") k.boom.triggerAttackRelease("A0", 1.2, now);
    else if (name === "dead") ["G4", "D4", "A3", "D3"].forEach((n, i) => k.tone.triggerAttackRelease(n, 0.22, now + i * 0.16));
  } catch (e) {}
}
function listen(w) {   // compare the world with the last frame and sound what changed
  const p = w.player, g = game, b = w.map.boss, now = { swing: p.swing > 0, dash: p.dash > 0, hp: p.hp, kills: w.map.kills || 0, gold: g.gold, potions: g.potions, level: g.level, weapon: g.weapon, gate: w.map.gate.open, foe: new Map([...w.map.mobs, b].filter((m) => m && m.alive).map((m) => [m, m.hp])), phase: b ? b.phase : 0, dead: w.scene === "dead", map: w.map };
  const was = SFX.last; SFX.last = now;
  if (!was || was.map !== now.map) return;
  if (now.swing && !was.swing) sfx("swing");
  if (now.dash && !was.dash) sfx("dash");
  if (now.kills > was.kills) sfx("kill"); else for (const [m, hp] of now.foe) if (hp < (was.foe.get(m) ?? hp) - 0.5) { sfx("hit"); break; }
  if (now.gate && !was.gate) sfx("gate");
  if (now.weapon > was.weapon) sfx("forge");
  if (now.hp < was.hp - 0.5) sfx("hurt");
  if (now.gold > was.gold) sfx("coin");
  if (now.potions < was.potions) sfx("potion");
  if (now.level > was.level) sfx("level");
  if (now.phase > was.phase && was.phase) sfx("boss");
  if (now.dead && !was.dead) sfx("dead");
}
function tintOf(map) { return TINT[(map.terrain || {}).feature] || ""; }
if (ART) for (const k in ART.png) { const i = new Image(); i.onload = () => { IMG[k] = i; if (window.Legacy17Art) window.Legacy17Art[k] = i; if (k === "cover") coverMenu(); }; i.src = ART.png[k]; }
// Avalon-17's cutout skeleton (rig.js + pose.js): limbs swing, wind up, recoil and fall as in the old game.
const L17 = window.Legacy17, POSE = new WeakMap();
const L17E = { age: 0, hero: null, world: { design: window.AVALON19_DESIGN || {} }, s: { kit: { slots: [-1, -1] } } };
const RIGPAD = [0, 1].map(() => { const c = document.createElement("canvas"); c.width = c.height = 1; return c; });
function rigged(body, k, x, y, h, dir, filter, opts = {}) {
  if (!L17 || !L17.ready() || k == null || k > 22) return false;
  let st = POSE.get(body);
  if (!st) { st = { i: Math.random() * 9, footPhase: 0, strideWeight: 0, lx: body.x, ly: body.y, hp: 1 }; POSE.set(body, st); }
  const moved = Math.hypot(body.x - st.lx, body.y - st.ly); st.lx = body.x; st.ly = body.y;
  st.footPhase += moved * 6; st.strideWeight += ((moved > 0.05 ? 1 : 0) - st.strideWeight) * 0.2;
  st.kind = Math.max(0, Math.min(11, k - 1)); st.boss = !!opts.boss; st.skill = opts.skill || "attack";
  st.x = body.x; st.y = body.y; st.hp = body.hp > 0 ? body.hp : 0;
  if (body.flinch > 0 && !st.hurt) st.hurtAt = L17E.age; st.hurt = body.flinch > 0;
  if (body.hp > 0 && body.alive !== false) st.deathAge = undefined; else { st.hp = 0; if (st.deathAge === undefined) st.deathAge = L17E.age; }
  if (opts.cast) { st.wind = opts.cast; st.delay = 0.6; } else if (st.wind) { st.wind = 0; st.struck = L17E.age; }
  if (opts.swing) st.swingAt = st.swingAt && L17E.age - st.swingAt < 300 ? st.swingAt : L17E.age;
  if (opts.dash) st.evadeAt = st.evadeAt && L17E.age - st.evadeAt < 300 ? st.evadeAt : L17E.age;
  const hero = k === 0; if (hero) L17E.hero = st;
  try {
    ctx.save(); ctx.fillStyle = "rgba(0,0,0,.35)"; ctx.beginPath(); ctx.ellipse(x, y, h * 0.32, Math.max(1.5, h * 0.07), 0, 0, 7); ctx.fill();
    if (filter) {   // the whole body is filtered once, on a canvas of its own size, not limb by limb on the screen
      const z = 4, half = Math.ceil(h * 1.6), up = Math.ceil(h * 2.1), W = half * 2 * z, H = (up + half) * z;
      const [a, b] = RIGPAD; for (const c of RIGPAD) { if (c.width < W || c.height < H) { c.width = Math.max(c.width, W); c.height = Math.max(c.height, H); } }
      const g = a.getContext("2d"), o = b.getContext("2d");
      g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, a.width, a.height); g.setTransform(z, 0, 0, z, (half - x) * z, (up - y) * z);
      L17.setCtx(g); try { L17.articulated(g, L17E, st, k, x, y, h, dir); } finally { L17.setCtx(ctx); }
      o.clearRect(0, 0, b.width, b.height); o.filter = filter; o.drawImage(a, 0, 0, W, H, 0, 0, W, H); o.filter = "none";
      ctx.drawImage(b, 0, 0, W, H, x - half, y - up, half * 2, up + half);
    } else { L17.setCtx(ctx); L17.articulated(ctx, L17E, st, k, x, y, h, dir); }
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
// Ground colours per chapter terrain: [deep, mid, light, detail, detail kind]
const GROUND = {
  ashfield: ["#2b2522", "#4a3c33", "#6d5a4a", "#ff8a3d", "ember"], forestfloor: ["#1f321d", "#3b5a2c", "#71903c", "#e0c060", "leaf"],
  mud: ["#1c221d", "#363d2e", "#545a3b", "#9db08e", "reed"], minefloor: ["#1d1714", "#3b2d25", "#5f4836", "#d08442", "pebble"],
  flagstone: ["#26272d", "#45464e", "#6a6b72", "#8f9a72", "tile"], riverbank: ["#121820", "#25303a", "#3d4a4a", "#6f8b7a", "reed"],
  courtyard: ["#2b2825", "#524c45", "#7a7268", "#a49c8a", "tile"], snow: ["#8ea3b8", "#c2d3e3", "#eef5fb", "#ffffff", "spark"],
  basalt: ["#120c0d", "#2a1c1b", "#46302a", "#ff5a1f", "ember"], meadow: ["#22422e", "#3e7048", "#86b878", "#f3e2ff", "flower"],
};
const LIQUID_COL = { lava: ["#b3200a", "#ff6a10", "#ffd060"], river: ["#06111d", "#173651", "#3d6f8f"], stream: ["#123f55", "#2f88a6", "#9fe3f0"],
  swamp: ["#141d12", "#34452a", "#6c7d4a"], lake: ["#1f4f7a", "#4f8fc0", "#e3f3ff"] };
const LIGHT = { dusk: ["#ff9a5a", 0.22, "#3a1830"], golden: ["#ffd27a", 0.2, "#2a2410"], fog: ["#dfe8e4", 0.16, "#202826"], torch: ["#ffb060", 0.26, "#080605"],
  holy: ["#fff4c8", 0.22, "#1a1a26"], night: ["#7fb0ff", 0.14, "#050a18"], grey: ["#d0d4dc", 0.1, "#1a1c22"], cold: ["#d8f0ff", 0.2, "#1a2a3a"],
  ember: ["#ff5a1f", 0.3, "#120404"], silver: ["#f0f4ff", 0.24, "#141a2a"] };
const FIELD_FOR = { forestfloor: 0, flagstone: 3, courtyard: 2, riverbank: 1, mud: 1, meadow: 0 };   // fields.png cells that suit a ground
function mix(a, b, t) { const p = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)); const x = p(a), y = p(b); return `rgb(${x.map((v, i) => Math.round(v + (y[i] - v) * t)).join(",")})`; }
function backdrop(map) {
  const ch = map.pack.map, beat = map.beat || 1, R = seeded(A.hash(map.pack.name) + map.stage * 977);
  const MW = A.W * T * BS, MH = A.H * T * BS, c = document.createElement("canvas"); c.width = MW; c.height = MH;
  CURMAP = map; map.anim = [];
  const g = c.getContext("2d"), ter = map.terrain || { ground: "meadow", feature: "stream", light: "golden" }, gc = GROUND[ter.ground] || GROUND.meadow;
  const NZ = window.ROT ? new ROT.Noise.Simplex() : null; if (window.ROT) ROT.RNG.setSeed(map.stage * 7919 + ch);
  const noise = (x, y) => NZ ? NZ.get(x, y) : Math.sin(x * 1.7 + y * 2.3 + map.stage) * Math.cos(x * 0.9 - y * 1.3);
  if (MADE[map.stage]) { map.masks = null; map.tall = []; const e = madePic(map.stage); if (e.dat && e.dat.width) { g.imageSmoothingEnabled = true; g.drawImage(e.dat, 0, 0, MW, MH); } return c; }   // the ground layer only, with holes where the water shows
  // 1. painted ground: two octaves of noise through the chapter's colour ramp, upscaled smooth
  const LW = MW / 8, LH = MH / 8, low = document.createElement("canvas"); low.width = LW; low.height = LH;
  const lg = low.getContext("2d"), img = lg.createImageData(LW, LH), hex = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const C0 = hex(gc[0]), C1 = hex(gc[1]), C2 = hex(gc[2]), off = map.stage * 13.7;
  for (let y = 0; y < LH; y++) for (let x = 0; x < LW; x++) {
    let v = noise(x / 46 + off, y / 46) * 0.6 + noise(x / 14 + off, y / 14) * 0.3 + noise(x / 4, y / 4 + off) * 0.1; v = (v + 1) / 2;
    const [A0, A1, t] = v < 0.5 ? [C0, C1, v * 2] : [C1, C2, (v - 0.5) * 2], i = (y * LW + x) * 4;
    for (let k = 0; k < 3; k++) img.data[i + k] = A0[k] + (A1[k] - A0[k]) * t;
    img.data[i + 3] = 255;
  }
  lg.putImageData(img, 0, 0);
  g.imageSmoothingEnabled = true; g.drawImage(low, 0, 0, MW, MH);
  const art = bgPic(map.stage), painted = art && art.ok;
  map.masks = masksOf(map, art);
  if (painted) { const im = art.img, sc = Math.max(MW / im.width, MH / im.height), w = im.width * sc, h = im.height * sc; g.imageSmoothingEnabled = false; g.drawImage(im, (MW - w) / 2, (MH - h) / 2, w, h); g.imageSmoothingEnabled = true; if (map.masks.sails) { const [mx, my, mr] = LOP[map.stage].mill, n = art.sails.height; g.drawImage(art.sails, n, 0, n, n, (mx - mr) * BS, (my - mr) * BS, 2 * mr * BS, 2 * mr * BS); } openings(g, map, MW, MH); }
  // 2. Avalon-17's own painting laid softly over grounds it suits
  if (!painted && IMG.fields && FIELD_FOR[ter.ground] != null) {
    const pic = IMG.fields, w = pic.width / 2, h = pic.height / 2, cell = FIELD_FOR[ter.ground], crop = 4 + (beat % 4) * 3;
    g.save(); g.globalAlpha = 0.28; g.globalCompositeOperation = "overlay";
    for (let q = 0; q < 4; q++) { const fx = q % 2 ? -1 : 1, fy = q > 1 ? -1 : 1; g.save(); g.translate((q % 2) * MW / 2 + (fx < 0 ? MW / 2 : 0), (q > 1 ? MH / 2 : 0) + (fy < 0 ? MH / 2 : 0)); g.scale(fx, fy); g.drawImage(pic, (cell % 2) * w + crop, Math.floor(cell / 2) * h + crop, w - 2 * crop, h - 2 * crop, 0, 0, MW / 2, MH / 2); g.restore(); }
    g.restore();
  }
  // 3. ground detail: leaves, embers, reeds, pebbles, flagstones, snow glints, flowers
  const U = T * BS, kind = gc[4];
  if (!painted && kind === "tile") {
    g.save(); g.globalAlpha = 0.22; g.strokeStyle = "#0b0c10"; g.lineWidth = 3;
    for (let y = 0; y < MH; y += U * 0.75) { const sh = (Math.floor(y / (U * 0.75)) % 2) * U * 0.5; for (let x = -U; x < MW; x += U) { if (noise(x / 300, y / 300 + 4) < -0.35) continue; g.strokeRect(x + sh + R() * 3, y, U * (0.9 + R() * 0.2), U * 0.75); } }
    g.restore();
  }
  for (let i = 0, n = painted ? 0 : 2600; i < n; i++) {
    const x = R() * MW, y = R() * MH, z = 0.6 + R();
    g.globalAlpha = 0.25 + R() * 0.45;
    if (kind === "leaf") { g.fillStyle = R() < 0.5 ? gc[3] : gc[2]; g.beginPath(); g.ellipse(x, y, 7 * z, 3 * z, R() * 3, 0, 6.29); g.fill(); }
    else if (kind === "ember") { if (R() < 0.12) { g.fillStyle = gc[3]; g.fillRect(x, y, 4 * z, 4 * z); } else { g.fillStyle = R() < 0.5 ? "#1a1412" : "#7a6a5e"; g.fillRect(x, y, 6 * z, 3 * z); } }
    else if (kind === "reed") { g.strokeStyle = gc[3]; g.lineWidth = 2; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 6, y - 14 * z); g.stroke(); }
    else if (kind === "pebble") { g.fillStyle = R() < 0.15 ? gc[3] : "#16110e"; g.beginPath(); g.ellipse(x, y, 5 * z, 3.5 * z, 0, 0, 6.29); g.fill(); }
    else if (kind === "spark") { g.fillStyle = R() < 0.3 ? "#ffffff" : "#a9c3dc"; g.fillRect(x, y, 3 * z, 3 * z); }
    else if (kind === "flower") { g.fillStyle = ["#f3e2ff", "#ffd6e8", "#fff2a8", "#cfe6ff"][Math.floor(R() * 4)]; g.beginPath(); g.arc(x, y, 3.2 * z, 0, 6.29); g.fill(); }
    else { g.fillStyle = R() < 0.5 ? gc[0] : gc[2]; g.fillRect(x, y, 5 * z, 3 * z); }
  }
  g.globalAlpha = 1;
  // 4. the chapter feature: lava, rivers, swamp, lake (blocking, with bridges), ice, cracks, rails, graves, ramparts (surface)
  paintFeature(g, map, ter, R, MW, MH, U);
  const QW = MW / 2, QH = MH / 2;
  // the worn road from start to exit
  if (map.keep && !painted) {
    const road = document.createElement("canvas"); road.width = A.W; road.height = A.H; const rg = road.getContext("2d"); rg.fillStyle = "rgb(120,96,64)";
    for (let y = 1; y < A.H - 1; y++) for (let x = 1; x < A.W - 1; x++) if (map.keep[y * A.W + x] && !(map.kind === "story" && x <= A.CAMP_W)) rg.fillRect(x, y, 1, 1);
    g.save(); g.globalAlpha = 0.22; g.imageSmoothingEnabled = true; g.drawImage(soft(road, 8, "blur(1.25px)", MW, MH), 0, 0, MW, MH); g.restore();
  }
  // rune circles and glow, as on the old courtyards
  for (let q = 0; q < (painted ? 0 : 4); q++) {
    const a = (0.2 + R() * 0.6 + (q % 2)) * QW, b = (0.25 + R() * 0.5 + (q >> 1)) * QH, tone = HOUSE[(ch + q + beat) % 11];
    const glow = g.createRadialGradient(a, b, 0, a, b, 520); glow.addColorStop(0, tone + "2a"); glow.addColorStop(1, tone + "00");
    g.fillStyle = glow; g.fillRect(a - 520, b - 520, 1040, 1040);
    if (map.keep && map.keep[Math.floor(b / T / BS) * A.W + Math.floor(a / T / BS)]) continue;
    g.save(); g.translate(a, b); g.scale(1, 0.62); g.rotate(R() * 6.28); g.strokeStyle = "#cfd79955"; g.lineWidth = 3;
    for (const r of [94, 106]) { g.beginPath(); g.arc(0, 0, r, 0, 6.29); g.stroke(); }
    for (let j = 0; j < 30; j++) { g.rotate(6.2832 / 30); g.fillStyle = tone + "88"; const z = j % 5 === 0 ? 9 : 4; g.beginPath(); g.moveTo(0, 100 - z); g.lineTo(z, 100); g.lineTo(0, 100 + z); g.lineTo(-z, 100); g.fill(); }
    g.restore();
  }
  for (let i = 0; i < (painted ? 0 : 520); i++) { g.fillStyle = i % 2 ? "#d1e8c62f" : "#020b225b"; g.fillRect(R() * MW, R() * MH, 4 + 10 * R(), 3 + 4 * R()); }
  // the scenery frame: a horizon of houses, gates, trees or peaks above the field, its far side below
  if (!painted) paintFrame(g, map, ter, R, MW, MH, U, "back");
  // obstacles, back to front
  const order = map.props.concat((map.corners || []).map((c) => ({ ...c, landmark: true }))).sort((a, b) => a.y - b.y || a.x - b.x);
  const tall = map.tall = [];
  for (const pr of order) {
    const n = pr.landmark ? 6 : 4, s = document.createElement("canvas"), X = Math.round((pr.x + 0.5 - n / 2) * U), base = pr.y + (pr.landmark ? 2 : 1), Y = Math.round((base + 0.5 - n) * U), before = (map.anim || []).length; s.width = s.height = n * U;
    const q = s.getContext("2d"); q.translate(-X, -Y); if (pr.landmark) paintLandmark(q, pr, map, R); else paintProp(q, pr, map, R);
    g.drawImage(s, X, Y); if ((map.anim || []).length === before) tall.push({ s, X, Y, n, x: (pr.x + 0.5) * T, base: base * T });
  }
  if (!painted) paintFrame(g, map, ter, R, MW, MH, U, "front");
  paintLight(g, map, ter, R, MW, MH);
  for (const o of tall) { const q = o.s.getContext("2d"); q.setTransform(1, 0, 0, 1, 0, 0); q.globalCompositeOperation = "source-in"; q.drawImage(c, -o.X, -o.Y); }   // the same light on the cut-outs
  return c;
}
// blur on a canvas z times smaller and stretch it back: a soft shape looks the same and costs a fraction
function soft(src, z, filter, MW, MH) {
  const c = document.createElement("canvas"); c.width = Math.ceil(MW / z); c.height = Math.ceil(MH / z);
  const o = c.getContext("2d"); o.imageSmoothingEnabled = true; o.filter = filter; o.drawImage(src, 0, 0, c.width, c.height); return c;
}
function maskOf(map, test, MW, MH) {   // a soft-edged mask of the tiles that pass test
  const m = document.createElement("canvas"); m.width = A.W; m.height = A.H; const mg = m.getContext("2d"), im = mg.createImageData(A.W, A.H);
  for (let i = 0; i < A.W * A.H; i++) if (test(map.feat[i])) { im.data[i * 4 + 3] = 255; }
  mg.putImageData(im, 0, 0);
  const big = document.createElement("canvas"); big.width = MW; big.height = MH; const bg = big.getContext("2d");
  bg.imageSmoothingEnabled = true; bg.drawImage(soft(m, 8, "blur(1.25px)", MW, MH), 0, 0, MW, MH);
  return big;
}
// ---------- the living picture: water runs, trees bend from the root, smoke leans with the wind as it rises, flames lick, sails turn
const CODES = ["", "water", "lava", "fire", "tree", "bush", "flag", "smoke", "boat"], LAYW = VW * 2, LAYH = VH * 2;
let LAY = null, GLINT = null;
function masksOf(map, art) {
  const W2 = A.W * T * 2, H2 = A.H * T * 2, ter = A.terrainOf ? A.terrainOf(map.pack) : {}, out = {}, make = (test, tiles) => {
    const c = document.createElement("canvas"); c.width = W2; c.height = H2; const g = c.getContext("2d"); let any = false;
    if (codes) { const im = g.createImageData(W2, H2); for (let i = 0; i < codes.length; i += 4) if (test(Math.round(codes[i] / 28))) { im.data[i + 3] = 255; any = true; } g.putImageData(im, 0, 0); }
    for (let i = 0; i < map.feat.length; i++) if (map.feat[i] === 2) g.clearRect((i % A.W) * T * 2, Math.floor(i / A.W) * T * 2, T * 2, T * 2);   // planks stand still over the stream
    if (tiles) for (let i = 0; i < map.feat.length; i++) if (map.feat[i] === 1 && map.solid[i]) { g.fillStyle = "#000"; g.fillRect((i % A.W) * T * 2, Math.floor(i / A.W) * T * 2, T * 2, T * 2); any = true; }
    return any ? c : null;
  };
  let codes = null;
  if (art && art.codes) { const c = document.createElement("canvas"); c.width = W2; c.height = H2; const g = c.getContext("2d", { willReadFrequently: true }); g.imageSmoothingEnabled = false; g.drawImage(art.codes, 0, 0, W2, H2); codes = g.getImageData(0, 0, W2, H2).data; }
  const hot = ter.feature === "lava";
  out.water = make((v) => v === 1, !hot); out.lava = make((v) => v === 2, hot); out.stand = make((v) => v > 2, false);
  if (art && art.sails && (LOP[map.stage] || {}).mill) { const n = art.sails.height, c = document.createElement("canvas"); c.width = c.height = n; const g = c.getContext("2d"); g.drawImage(art.sails, 0, 0, n, n, 0, 0, n, n); g.globalCompositeOperation = "source-atop"; g.fillStyle = "rgba(5,7,12,.3)"; g.fillRect(0, 0, n, n); out.sails = c; }
  return out;
}
function glint() {   // a soft net of light, the same at all four edges
  const n = 96, c = document.createElement("canvas"); c.width = c.height = n; const g = c.getContext("2d"), im = g.createImageData(n, n), w = 6.2832 / n;
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = Math.sin(x * w * 2 + 1.7 * Math.sin(y * w * 2)) + Math.sin(y * w * 5 + 1.3 * Math.sin(x * w * 3)) + Math.sin((x + y) * w * 3), i = (y * n + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = Math.max(0, 1 - Math.abs(v) * 2.2) * 255; }
  g.putImageData(im, 0, 0); return c;
}
function moveScene(map, bg, cx, cy, t) {
  const m = map.masks; if (!m) return;
  if (!LAY) { LAY = document.createElement("canvas"); LAY.width = LAYW; LAY.height = LAYH; GLINT = glint(); }
  const l = LAY.getContext("2d"), K = BS / 2, rows = (x, y, w, h, step, off) => { for (let q = 0; q < h; q += step) { const hh = Math.min(step, h - q); l.drawImage(bg, (cx * 2 + x + off(y + q)) * K, (cy * 2 + y + q) * K, w * K, hh * K, x, y + q, w, hh); } };
  const begin = () => { l.setTransform(1, 0, 0, 1, 0, 0); l.globalCompositeOperation = "source-over"; l.globalAlpha = 1; l.clearRect(0, 0, LAYW, LAYH); }, end = (mask) => { l.setTransform(1, 0, 0, 1, 0, 0); l.globalAlpha = 1; l.globalCompositeOperation = "destination-in"; l.drawImage(mask, cx * 2, cy * 2, LAYW, LAYH, 0, 0, LAYW, LAYH); ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(LAY, 0, 0, VW, VH); ctx.restore(); };
  for (const kind of ["water", "lava"]) {
    if (!m[kind]) continue;
    const hot = kind === "lava", v = hot ? 0.35 : 1; begin();
    l.drawImage(bg, cx * BS, cy * BS, VW * BS, VH * BS, 0, 0, LAYW, LAYH);
    rows(0, 0, LAYW, LAYH, 4, (y) => { const Y = y + cy * 2; return Math.sin(Y * 0.16 + t * 2.1 * v) * 1.7 + Math.sin(Y * 0.047 - t * 1.3 * v) * 1.6; });
    if (!GLINT.pat) GLINT.pat = l.createPattern(GLINT, "repeat");
    l.globalCompositeOperation = hot ? "lighter" : "screen"; l.fillStyle = GLINT.pat;
    for (const [dx, dy, a, z] of [[9, 3, hot ? 0.16 : 0.2, 1], [-6, 5, hot ? 0.1 : 0.13, 1.6]]) { const ox = (((t * dx * v - cx * 2) % (96 * z)) + 96 * z) % (96 * z), oy = (((t * dy * v - cy * 2) % (96 * z)) + 96 * z) % (96 * z); l.setTransform(z, 0, 0, z * 0.6, ox - 96 * z, (oy - 96 * z) * 0.6); l.globalAlpha = a * (hot ? 1 + 0.4 * Math.sin(t * 2) : 1); l.fillRect(0, 0, LAYW / z + 200, LAYH / z / 0.6 + 200); }
    if (hot) { l.setTransform(1, 0, 0, 1, 0, 0); l.globalAlpha = 0.1 + 0.08 * Math.sin(t * 1.7); l.fillStyle = "#ff7a20"; l.fillRect(0, 0, LAYW, LAYH); }
    end(m[kind]);
  }
  const parts = ((LOP[map.stage] || {}).parts || []).filter((q) => q[0] === "lamp" ? q[1] > cx - 40 && q[1] < cx + VW + 40 && q[2] > cy - 40 && q[2] < cy + VH + 40 : q[3] > cx && q[1] < cx + VW && q[4] > cy && q[2] < cy + VH);
  if (m.stand && parts.length) {
    begin();
    for (const [kind, x0, y0, x1, y1] of parts) {
      if (kind === "lamp") continue;
      const X = Math.max(0, Math.floor((x0 - cx) * 2) - 2), Y = Math.max(0, Math.floor((y0 - cy) * 2)), R = Math.min(LAYW, Math.ceil((x1 - cx) * 2) + 2), B = Math.min(LAYH, Math.ceil((y1 - cy) * 2)), foot = (y1 - cy) * 2, tall = Math.max(6, (y1 - y0) * 2), ph = x0 * 0.05 + y0 * 0.03;
      if (R <= X || B <= Y) continue;
      const up = (y) => Math.min(1, (foot - y) / tall), gust = 0.6 + 0.4 * Math.sin(t * 0.45 + x0 * 0.01);   // up: 0 at the foot, 1 at the top
      const off = kind === "tree" ? (y) => Math.pow(up(y), 1.7) * Math.min(5, tall * 0.03) * gust * Math.sin(t * 1.4 + ph)
        : kind === "bush" ? (y) => up(y) * Math.min(2.6, tall * 0.06) * gust * Math.sin(t * 2.3 + ph)
        : kind === "flag" ? (y) => (1 - up(y)) * 2.6 * Math.sin(t * 3.4 + (y - Y) * 0.16 + ph)   // hangs from the top
        : kind === "smoke" ? (y) => Math.pow(up(y), 1.1) * Math.min(9, tall * 0.07) * Math.sin(t * 1.2 + (foot - y) * -0.05 + ph)
        : kind === "fire" ? (y) => up(y) * Math.min(4, tall * 0.16) * Math.sin(t * 11 + (foot - y) * -0.45 + ph)
        : () => 0;
      const lift = kind === "boat" ? Math.sin(t * 1.1 + ph) * 1.6 : 0;
      if (lift) l.drawImage(bg, (cx * 2 + X) * K, (cy * 2 + Y + lift) * K, (R - X) * K, (B - Y) * K, X, Y, R - X, B - Y); else rows(X, Y, R - X, B - Y, kind === "fire" ? 2 : 3, off);
    }
    end(m.stand);
  }
  ctx.save();
  for (const q of parts) {
    if (q[0] === "lamp" || q[0] === "fire") {
      const lamp = q[0] === "lamp", x = (lamp ? q[1] : (q[1] + q[3]) / 2) - cx, y = (lamp ? q[2] : q[2] + (q[4] - q[2]) * 0.6) - cy, r = lamp ? 20 : Math.max(12, Math.min(34, (q[4] - q[2]) * 1.8)), f = 0.2 + 0.05 * Math.sin(t * 7 + q[1]) + 0.04 * Math.sin(t * 13.7 + q[2]), col = lamp ? q[3] : "#ff9a3a";
      const g = ctx.createRadialGradient(x, y, 1, x, y, r); g.addColorStop(0, col); g.addColorStop(1, col + "00"); ctx.globalCompositeOperation = "lighter"; ctx.globalAlpha = f; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
      if (!lamp) for (let i = 0; i < 4; i++) { const k = (t * 0.7 + i / 4 + q[1] * 0.1) % 1; ctx.globalAlpha = (1 - k) * 0.9; ctx.fillStyle = "#ffd36a"; ctx.fillRect(x + Math.sin(i * 9 + t * 3) * 4 * k + (i - 1.5) * 1.5, y - k * 20, 0.9, 0.9); }
      ctx.globalCompositeOperation = "source-over";
    } else if (q[0] === "smoke" && q[4] - q[2] > (q[3] - q[1]) * 0.7) {   // new puffs leave the chimney, grow and fade
      const lean = (q[1] + q[3]) / 2 > (A.W * T) / 2 ? 0.25 : 0.25, w = q[3] - q[1], h = q[4] - q[2];
      for (let i = 0; i < 6; i++) { const k = (t * 0.13 + i / 6) % 1, x = q[1] + w * (0.25 + lean * k * 1.6) + Math.sin(t * 0.9 + i * 2 + k * 5) * 2.5 * k - cx, y = q[4] - h * 1.05 * k - cy, r = 2 + w * 0.2 * k; const g = ctx.createRadialGradient(x, y, 0, x, y, r + 1); g.addColorStop(0, "rgba(190,186,184,.5)"); g.addColorStop(1, "rgba(190,186,184,0)"); ctx.globalAlpha = Math.sin(k * 3.14) * 0.5; ctx.fillStyle = g; ctx.fillRect(x - r - 1, y - r - 1, 2 * r + 2, 2 * r + 2); }
    }
  }
  if (m.sails) { const [mx, my, mr] = LOP[map.stage].mill; ctx.globalAlpha = 1; ctx.imageSmoothingEnabled = true; ctx.translate(mx - cx, my - cy); ctx.rotate(t * 0.55 + 0.12 * Math.sin(t * 0.4)); ctx.drawImage(m.sails, -mr, -mr, 2 * mr, 2 * mr); }
  ctx.restore();
}
// The way in and the way out are cut through the painted border with ground from the same picture, and what is closed lies a little darker: one sees where one can walk.
// ---------- maps made layer by layer (map19.py): water, ground, floating leaves, then everything that stands, each a picture of its own
let DIM = null; const MADE = A.MAPS || {}, MP = 2.5;   // their pictures have 2.5 px for each of the game's
function madePic(stage) {
  let e = BGPIC[stage];
  if (!e) { const src = MADE[stage].pics || {}; e = BGPIC[stage] = { ok: true, done: false, wait: 0, made: true };
    for (const k in src) { const i = e[k] = new Image(); e.wait++; i.onload = i.onerror = () => { e.wait--; e.done = !e.wait; BG = null; }; i.src = src[k]; } if (!e.wait) e.done = true; }
  return e;
}
function wind(x, y, t) {   // gusts wander over the land from the west: neighbours lean together, one after the other
  const gust = 0.35 + 0.65 * Math.pow(0.5 + 0.5 * Math.sin(t * 0.55 - x * 0.011 + y * 0.004), 1.5);
  return gust * (0.45 + 0.75 * Math.sin(t * 1.7 - x * 0.03 + y * 0.02)) + 0.12 * Math.sin(t * 3.9 + x * 0.21 + y * 0.13);
}
const SWAY = { reeds: [0.13, 1.6], tuft: [0.2, 1.2], fern: [0.11, 1.2], tree: [0.017, 2] };   // how far the top goes for its height, and how the bend gathers toward the top
function madeWater(map, cx, cy, t) {
  const e = madePic(map.stage); if (!e.nuoc || !e.nuoc.width) return;
  if (!LAY) { LAY = document.createElement("canvas"); LAY.width = LAYW; LAY.height = LAYH; GLINT = glint(); }
  const l = LAY.getContext("2d"), K = MP / 2; l.setTransform(1, 0, 0, 1, 0, 0); l.globalAlpha = 1; l.globalCompositeOperation = "source-over"; l.imageSmoothingEnabled = true;
  l.drawImage(e.nuoc, cx * MP, cy * MP, VW * MP, VH * MP, 0, 0, LAYW, LAYH);
  for (let y = 0; y < LAYH; y += 3) { const Y = y + cy * 2, far = Math.max(0.12, Math.min(1, (Y - 130) / 90)), off = (Math.sin(Y * 0.15 + t * 1.9) * 1.7 + Math.sin(Y * 0.043 - t * 1.1) * 1.8) * far; l.drawImage(e.nuoc, cx * MP + off * K, cy * MP + y * K, VW * MP, 3 * K, 0, y, LAYW, 3); }
  if (!GLINT.pat) GLINT.pat = l.createPattern(GLINT, "repeat");
  l.globalCompositeOperation = "screen"; l.fillStyle = GLINT.pat; const top = Math.max(0, 200 - cy * 2);   // the misty distance does not glitter
  for (const [dx, dy, a, z] of [[7, 2, 0.13, 1.2], [-5, 4, 0.09, 1.9]]) { const n = 96 * z, ox = (((t * dx - cx * 2) % n) + n) % n, oy = (((t * dy - cy * 2) % n) + n) % n; l.save(); l.beginPath(); l.rect(0, top, LAYW, LAYH); l.clip(); l.setTransform(z, 0, 0, z, ox - n, oy - n); l.globalAlpha = a; l.fillRect(0, 0, LAYW / z + 2 * 96, LAYH / z + 2 * 96); l.restore(); }
  l.setTransform(1, 0, 0, 1, 0, 0); l.globalCompositeOperation = "source-over";
  for (let i = 0; i < 3; i++) { const b = e["bot" + i]; if (!b || !b.width) continue; l.globalAlpha = 0.34 * Math.max(0, Math.sin(t * 1.25 - i * 1.5)) + (i ? 0 : 0.12); l.drawImage(b, cx * MP / 2, cy * MP / 2, VW * MP / 2, VH * MP / 2, 0, 0, LAYW, LAYH); }   // little waves run up the bank: outer, middle, inner
  l.globalAlpha = 1; ctx.imageSmoothingEnabled = true; ctx.drawImage(LAY, 0, 0, VW, VH);
  const s = (MADE[map.stage].atlas || {}).lily; if (s && e.vat) for (const [x, y] of MADE[map.stage].lily) { const X = x * T - cx + Math.sin(t * 0.6 + x) * 0.7, Y = y * T - cy + Math.sin(t * 0.9 + x * 2) * 0.5, w = s[2] / MP, h = s[3] / MP; if (X > -w && X < VW + w && Y > -h && Y < VH + h) ctx.drawImage(e.vat, s[0], s[1], s[2], s[3], X - w / 2, Y - h / 2, w, h); }
  ctx.imageSmoothingEnabled = false;
}
function madePiece(g, map, q, cx, cy, t, push) {   // one standing piece; its foot never moves
  const [kind, qx, qy] = q, info = MADE[map.stage], e = madePic(map.stage), s = info.atlas[q[4] || kind]; if (!s || !e.vat || !e.vat.width) return;
  const w = s[2] / MP, h = s[3] / MP, x = qx * T - cx, y = qy * T - cy + 2, sw = SWAY[kind.split("_")[0]], ax = -(s[4] ?? 0.5) * w, lean = sw && t != null ? Math.max(-1.6, Math.min(1.6, wind(qx * T, qy * T, t) + (push || 0))) * sw[0] * h : 0;
  g.save(); g.translate(x, y); const L = lean;   // a turned piece is turned in its own picture, with the light still from the left
  if (!sw || !lean) g.drawImage(e.vat, s[0], s[1], s[2], s[3], ax, -h, w, h);
  else if (h < 20) { g.transform(1, 0, -L / h, 1, 0, 0); g.drawImage(e.vat, s[0], s[1], s[2], s[3], ax, -h, w, h); }
  else { const n = Math.min(24, Math.ceil(h / 5)), at = (v) => L * Math.pow(v, sw[1]);   // slices, each slanted to meet the next, so the bend has no steps
    for (let i = 0; i < n; i++) { const v0 = i / n, v1 = (i + 1) / n, y0 = -h * v0, hh = h / n, k = (at(v1) - at(v0)) / hh, over = i < n - 1 ? 0.25 : 0; g.save(); g.transform(1, 0, -k, 1, at(v0) + k * y0, 0); const sh = s[3] / n, so = over * MP; g.drawImage(e.vat, s[0], s[1] + s[3] - sh * (i + 1) - so, s[2], sh + so, ax, y0 - hh - over, w, hh + over); g.restore(); } }
  g.restore();
}
function flame(x, y, t, z) {
  ctx.save(); ctx.globalCompositeOperation = "lighter";
  for (const [c, r, up] of [["255,90,20", 1, 1], ["255,170,40", 0.68, 0.8], ["255,236,150", 0.36, 0.55]]) for (let i = 0; i < 3; i++) {
    const a = t * (7 + i) + i * 2.1, h = z * up * (1 + 0.22 * Math.sin(a) + 0.12 * Math.sin(a * 1.7)), w = z * 0.42 * r, X = x + (i - 1) * w * 0.7, tip = Math.sin(a * 0.8 + 1) * z * 0.14;
    ctx.fillStyle = `rgba(${c},.42)`; ctx.beginPath(); ctx.moveTo(X - w, y); ctx.quadraticCurveTo(X - w * 1.1, y - h * 0.45, X + tip, y - h); ctx.quadraticCurveTo(X + w * 1.1, y - h * 0.45, X + w, y); ctx.quadraticCurveTo(X, y + w * 0.5, X - w, y); ctx.fill(); }
  for (let i = 0; i < 5; i++) { const k = (t * 0.55 + i / 5) % 1; ctx.fillStyle = `rgba(255,190,90,${(1 - k) * 0.9})`; ctx.fillRect(x + Math.sin(i * 9 + t * 2.4) * 5 * k + (i - 2) * 1.4, y - z * 0.6 - k * 24, 0.9, 0.9); }
  ctx.restore();
}
function glow(x, y, r, c, a) { const g = ctx.createRadialGradient(x, y, 1, x, y, r); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(0.35, `rgba(${c},${a * 0.45})`); g.addColorStop(1, `rgba(${c},0)`); ctx.save(); ctx.globalCompositeOperation = "lighter"; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r); ctx.restore(); }
function madeStand(map, cx, cy, t, p, add, veil) {
  const info = MADE[map.stage];
  for (const q of info.stand) {
    const s = info.atlas[q[4] || q[0]]; if (!s) continue; const w = s[2] / MP, h = s[3] / MP, x = q[1] * T, y = q[2] * T;
    if (x + w / 2 < cx - 6 || x - w / 2 > cx + VW + 6 || y < cy - 4 || y - h > cy + VH + 4) continue;
    add(y, () => {
      let push = 0; if (h < 50 && SWAY[q[0].split("_")[0]]) for (const b of [p, ...map.mobs]) { if (b.alive === false) continue; const dx = x - b.x, dy = y - (b.y + A.FEET); if (Math.abs(dx) < 9 && Math.abs(dy) < 7) push += (dx < 0 ? -1 : 1) * (1 - Math.abs(dx) / 9) * 1.5; }   // plants bend away from whoever goes through them
      if (h > 24) ctx.globalAlpha = veil(x, y, w * 0.8, h); ctx.imageSmoothingEnabled = true; madePiece(ctx, map, q, cx, cy, t, push); ctx.imageSmoothingEnabled = false; ctx.globalAlpha = 1;
      const mv = info.moves[q[0]]; if (mv === "flame") { flame(x - cx, y - cy - h * 0.38, t, 13); }
    });
  }
}
function madeAir(map, cx, cy, t) {   // light, smoke and mist lie over everything
  const info = MADE[map.stage], D = info.dim; ctx.imageSmoothingEnabled = true;
  if (D) {   // the land lies in a dim grey light; round lamps and fires everything, people too, comes back to its full colour
    if (!DIM) { DIM = document.createElement("canvas"); DIM.width = VW / 2; DIM.height = VH / 2; }
    const l = DIM.getContext("2d"), rgb = (v) => v.map((c) => Math.round(c * 255)).join(","); l.globalCompositeOperation = "source-over"; l.fillStyle = `rgb(${rgb(D)})`; l.fillRect(0, 0, VW, VH); l.globalCompositeOperation = "lighter";
    for (const q of info.stand) { const L = (info.lights || {})[q[0]]; if (!L) continue; const s = info.atlas[q[4] || q[0]], w = s[2] / MP, h = s[3] / MP, x = q[1] * T - cx + ((q[3] ? 1 - L[0] : L[0]) - (s[4] ?? 0.5)) * w, y = q[2] * T - cy - h * (1 - L[1]) / 2, r = L[3] * 2.3 * (1 + 0.05 * Math.sin(t * 6.3 + q[1] * 5) + 0.03 * Math.sin(t * 11.7 + q[2])); if (x < -r || x > VW + r || y < -r || y > VH + r) continue;
      const g = l.createRadialGradient(x / 2, y / 2, 0, x / 2, y / 2, r / 2); g.addColorStop(0, `rgba(${L[2]},.62)`); g.addColorStop(0.35, `rgba(${L[2]},.34)`); g.addColorStop(1, `rgba(${L[2]},0)`); l.fillStyle = g; l.fillRect((x - r) / 2, (y - r) / 2, r, r); }
    ctx.save(); ctx.globalCompositeOperation = "multiply"; ctx.drawImage(DIM, 0, 0, VW, VH); ctx.restore();
  }
  for (const q of info.stand) {
    const s = info.atlas[q[4] || q[0]], mv = info.moves[q[0]]; if (!s || !/glow|flame|smoke/.test(mv)) continue; const w = s[2] / MP, h = s[3] / MP, L = (info.lights || {})[q[0]] || [0.5, 0.4, "255,170,80", 30], x = q[1] * T - cx + ((q[3] ? 1 - L[0] : L[0]) - (s[4] ?? 0.5)) * w, y = q[2] * T - cy + 2 - h * (1 - L[1]);
    if (x < -70 || x > VW + 70 || y < -70 || y > VH + 90) continue; const f = 1 + 0.12 * Math.sin(t * 6.3 + q[1] * 5) + 0.07 * Math.sin(t * 11.7 + q[2]);
    glow(x, y, L[3] * 0.55 * f, L[2], 0.42); glow(q[1] * T - cx, q[2] * T - cy, L[3] * 1.3 * f, L[2], 0.10);
    if (mv === "smoke") for (let i = 0; i < 7; i++) { const k = (t * 0.12 + i / 7) % 1, sx = q[1] * T - cx + (L[4] || 0) * w + k * 14 + Math.sin(t * 0.8 + i * 2 + k * 5) * 3 * k, sy = q[2] * T - cy - h - k * 44, r = 2.5 + 9 * k, g = ctx.createRadialGradient(sx, sy, 0, sx, sy, r); g.addColorStop(0, `rgba(196,204,206,${0.3 * (1 - k) * Math.min(1, k * 6)})`); g.addColorStop(1, "rgba(196,204,206,0)"); ctx.fillStyle = g; ctx.fillRect(sx - r, sy - r, 2 * r, 2 * r); }
  }
  for (let i = 0; i < 10; i++) {   // banks of mist, thicker over the far lake
    const r = 55 + (i * 37) % 50, sx = A.W * T + 2 * r, X = ((((i * 197 + t * (4 + i % 4 * 1.6)) % sx) + sx) % sx) - r - cx, Y = (i < 6 ? 50 + (i * 23) % 60 : 190 + (i * 71) % 230) + Math.sin(t / 7 + i) * 7 - cy; if (X < -r || X > VW + r || Y < -r || Y > VH + r) continue;
    ctx.save(); ctx.translate(X, Y); ctx.scale(1.7, 0.6); const g = ctx.createRadialGradient(0, 0, 0, 0, 0, r); g.addColorStop(0, `rgba(196,212,210,${i < 6 ? 0.2 : 0.11})`); g.addColorStop(1, "rgba(196,212,210,0)"); ctx.fillStyle = g; ctx.fillRect(-r, -r, 2 * r, 2 * r); ctx.restore();
  }
  ctx.imageSmoothingEnabled = false;
}
function still(map) {   // the whole map in one picture, for the reviewers
  const bg = backdrop(map); if (!MADE[map.stage]) return bg; const e = madePic(map.stage), c = document.createElement("canvas"); c.width = bg.width; c.height = bg.height; const g = c.getContext("2d"); g.drawImage(e.nuoc, 0, 0, c.width, c.height); g.drawImage(bg, 0, 0); g.scale(BS, BS);
  for (const q of MADE[map.stage].stand.slice().sort((a, b) => a[2] - b[2])) madePiece(g, map, q, 0, 0, null); return c;
}
function openings(g, map, MW, MH) {
  const U = T * BS, room = map.room, dark = document.createElement("canvas"); dark.width = A.W; dark.height = A.H; const dg = dark.getContext("2d"); dg.fillStyle = "#05070c";
  const cut = (n, right) => {
    if (n < 1) return;
    const w = (n + 1.5) * U, h = 5 * U, y = 11.5 * U, c = document.createElement("canvas"); c.width = w; c.height = h; const q = c.getContext("2d"), from = (right ? W0(map, 1, n + 2) : W0(map, 0, n + 2)) * U;
    q.drawImage(g.canvas, from, y, w, h, 0, 0, w, h); q.globalCompositeOperation = "destination-in";
    const side = q.createLinearGradient(0, 0, w, 0); side.addColorStop(right ? 0 : 1, "#0000"); side.addColorStop(right ? 1.5 * U / w : 1 - 1.5 * U / w, "#000"); side.addColorStop(right ? 1 : 0, "#000"); q.fillStyle = side; q.fillRect(0, 0, w, h);
    const up = q.createLinearGradient(0, 0, 0, h); up.addColorStop(0, "#0000"); up.addColorStop(0.12, "#000"); up.addColorStop(0.88, "#000"); up.addColorStop(1, "#0000"); q.fillStyle = up; q.fillRect(0, 0, w, h);
    g.drawImage(c, right ? MW - w : 0, y);
  };
  if (map.kind !== "story") cut(room.cutL, false);
  if (map.gate.x > 0) cut(room.cutR, true);
  for (let y = 0; y < A.H; y++) for (let x = 0; x < A.W; x++) if (x + 0.5 < room.L || y + 0.5 < room.T || x + 0.5 > A.W - room.R || y + 0.5 > room.B) { if (!map.open[y * A.W + x]) dg.fillRect(x, y, 1, 1); }   // the border only: no shadow patches round the things in the yard
  g.save(); g.globalAlpha = 0.3; g.imageSmoothingEnabled = true; g.drawImage(soft(dark, 8, "blur(1px)", MW, MH), 0, 0, MW, MH); g.restore();
}
// first column of a stretch of open ground n tiles wide on the rows of the road, nearest that side
function W0(map, right, n) {
  const free = (x) => { for (let k = 0; k < n; k++) for (let y = 11; y < 17; y++) if (map.shut[y * A.W + x + k]) return false; return true; };
  for (let i = map.kind === "story" ? 13 : 4; i < 30; i++) { const x = right ? A.W - i - n : i; if (x > 0 && x + n < A.W && free(x)) return x; }
  return 15;
}
function paintFeature(g, map, ter, R, MW, MH, U) {
  const f = ter.feature, col = LIQUID_COL[f];
  if (col) {
    const mask = maskOf(map, (v) => v === 1, MW, MH), layer = document.createElement("canvas"); layer.width = MW; layer.height = MH;
    const lg = layer.getContext("2d");
    // shore: a darker rim
    g.save(); g.globalAlpha = 0.75; g.drawImage(soft(mask, 6, "blur(1px) brightness(0.35)", MW, MH), -6, 8, MW, MH); g.restore();
    const grd = lg.createLinearGradient(0, 0, MW * 0.3, MH); grd.addColorStop(0, col[1]); grd.addColorStop(1, col[0]);
    lg.fillStyle = grd; lg.fillRect(0, 0, MW, MH);
    for (let i = 0; i < 900; i++) {   // ripples, crust, scum
      const x = R() * MW, y = R() * MH; lg.globalAlpha = 0.25 + R() * 0.5;
      if (f === "lava") { lg.fillStyle = R() < 0.6 ? col[2] : "#2a0a04"; lg.beginPath(); lg.ellipse(x, y, 14 + R() * 30, 5 + R() * 10, R() * 3, 0, 6.29); lg.fill(); }
      else if (f === "swamp") { lg.fillStyle = R() < 0.5 ? col[2] : "#0b120a"; lg.beginPath(); lg.arc(x, y, 3 + R() * 9, 0, 6.29); lg.fill(); }
      else { lg.strokeStyle = col[2]; lg.lineWidth = 2; lg.beginPath(); lg.moveTo(x, y); lg.quadraticCurveTo(x + 14, y - 4, x + 28 + R() * 20, y); lg.stroke(); }
    }
    lg.globalAlpha = 1; lg.globalCompositeOperation = "destination-in"; lg.drawImage(mask, 0, 0);
    if (f === "lava") { g.save(); g.globalAlpha = 0.55; g.globalCompositeOperation = "lighter"; g.drawImage(soft(layer, 13, "blur(2px)", MW, MH), 0, 0, MW, MH); g.restore(); }
    g.drawImage(layer, 0, 0);
  }
    // bridges where the road crosses, also over a stream in the picture
    for (let y = 0; y < A.H; y++) for (let x = 0; x < A.W; x++) if (map.feat[y * A.W + x] === 2) {
      const X = x * U, Y = y * U;
      g.fillStyle = "#00000066"; g.fillRect(X - 4, Y + 6, U + 8, U);
      if (f === "lava") { g.fillStyle = "#4b403b"; g.fillRect(X - 3, Y, U + 6, U); g.fillStyle = "#6e625b"; for (let k = 0; k < 3; k++) g.fillRect(X + k * U / 3, Y + 4, U / 3 - 4, U - 8); }
      else { g.fillStyle = "#5a3d24"; g.fillRect(X - 3, Y, U + 6, U); g.fillStyle = "#7d5733"; for (let k = 0; k < 4; k++) g.fillRect(X - 3, Y + k * U / 4 + 2, U + 6, U / 4 - 5); }
    }
  const marks = (fn) => { for (let y = 0; y < A.H; y++) for (let x = 0; x < A.W; x++) if (map.feat[y * A.W + x] === 3) fn(x * U, y * U); };
  if (f === "ice") { const mask = maskOf(map, (v) => v === 3, MW, MH), l = document.createElement("canvas"); l.width = MW; l.height = MH; const lg = l.getContext("2d");
    const grd = lg.createLinearGradient(0, 0, MW, MH); grd.addColorStop(0, "#d8f3ff"); grd.addColorStop(1, "#8fc4e6"); lg.fillStyle = grd; lg.fillRect(0, 0, MW, MH);
    lg.strokeStyle = "#ffffffaa"; lg.lineWidth = 3; for (let i = 0; i < 260; i++) { const x = R() * MW, y = R() * MH; lg.beginPath(); lg.moveTo(x, y); lg.lineTo(x + 30 * R(), y + 18 * R()); lg.stroke(); }
    lg.globalCompositeOperation = "destination-in"; lg.drawImage(mask, 0, 0); g.save(); g.globalAlpha = 0.8; g.drawImage(l, 0, 0); g.restore(); }
  if (f === "cracks") marks((X, Y) => { g.save(); g.strokeStyle = "#ff7a2a"; g.shadowColor = "#ff5a00"; g.shadowBlur = 18; g.lineWidth = 4; g.beginPath(); g.moveTo(X + R() * U, Y); for (let k = 0; k < 3; k++) g.lineTo(X + R() * U, Y + (k + 1) * U / 3); g.stroke(); g.restore(); });
  if (f === "rails") marks((X, Y) => { g.fillStyle = "#3a2a1e"; for (let k = 0; k < 3; k++) g.fillRect(X + k * U / 3 + 4, Y + 8, 10, U - 16); g.fillStyle = "#9aa3ad"; g.fillRect(X, Y + 14, U, 5); g.fillRect(X, Y + U - 19, U, 5); });
  if (f === "graves") marks((X, Y) => { if (R() < 0.45) { g.fillStyle = "#00000055"; g.fillRect(X + 14, Y + U - 14, 34, 8); g.fillStyle = "#8a8f96"; g.beginPath(); g.moveTo(X + 16, Y + U - 12); g.lineTo(X + 16, Y + 22); g.arc(X + 31, Y + 22, 15, Math.PI, 0); g.lineTo(X + 46, Y + U - 12); g.fill(); g.fillStyle = "#5c6168"; g.fillRect(X + 28, Y + 24, 6, 18); g.fillRect(X + 22, Y + 30, 18, 5); } else { g.fillStyle = "#2f3a2a66"; g.fillRect(X, Y, U, U); } });
  if (f === "ramparts") marks((X, Y) => { g.fillStyle = R() < 0.5 ? "#5d5750" : "#45403a"; g.fillRect(X + R() * 20, Y + R() * 20, 18 + R() * 20, 12 + R() * 14); });
}
function paintLight(g, map, ter, R, MW, MH) {
  const [tint, a, dark] = LIGHT[ter.light] || LIGHT.golden, beat = map.beat || 1, deeper = map.kind === "boss" ? 1 : (beat - 1) / 9;
  g.save();
  // darker and moodier deeper into the chapter; the boss lair darkest
  g.globalCompositeOperation = "multiply"; g.fillStyle = mix(dark.length === 7 ? "#ffffff" : "#ffffff", dark, 0.15 + deeper * 0.35); g.fillRect(0, 0, MW, MH);
  g.globalCompositeOperation = "screen";
  const pools = ter.light === "torch" || ter.light === "night" ? 7 : 3;
  for (let i = 0; i < pools; i++) { const x = R() * MW, y = R() * MH, r = 380 + R() * 500, grd = g.createRadialGradient(x, y, 0, x, y, r); grd.addColorStop(0, tint + Math.round(a * 255).toString(16).padStart(2, "0")); grd.addColorStop(1, tint + "00"); g.fillStyle = grd; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  if (ter.light === "holy" || ter.light === "golden") for (let i = 0; i < 5; i++) { const x = R() * MW; g.fillStyle = tint + "1c"; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 160, 0); g.lineTo(x - 260, MH); g.lineTo(x - 420, MH); g.fill(); }
  if (ter.light === "fog" || ter.light === "cold") for (let i = 0; i < 40; i++) { const x = R() * MW, y = R() * MH, r = 200 + R() * 300, grd = g.createRadialGradient(x, y, 0, x, y, r); grd.addColorStop(0, tint + "20"); grd.addColorStop(1, tint + "00"); g.fillStyle = grd; g.fillRect(x - r, y - r, 2 * r, 2 * r); }
  if (ter.light === "silver") for (let i = 0; i < 300; i++) { g.fillStyle = "#ffffff" + (40 + Math.floor(R() * 120)).toString(16); g.fillRect(R() * MW, R() * MH, 3, 3); }
  g.globalCompositeOperation = "source-over";
  const v = g.createRadialGradient(MW / 2, MH / 2, Math.min(MW, MH) * 0.35, MW / 2, MH / 2, Math.max(MW, MH) * 0.75); v.addColorStop(0, "#00000000"); v.addColorStop(1, "#000000" + Math.round(90 + deeper * 60).toString(16));
  g.fillStyle = v; g.fillRect(0, 0, MW, MH);
  g.restore();
}
function slab(g, x, y, r, tone, R) {
  g.fillStyle = "#07081970"; g.beginPath(); g.ellipse(x, y + 5, r + 11, r * 0.5, 0, 0, 6.29); g.fill();
  for (let i = 0; i < 3; i++) {
    const a = r - i * 4; g.fillStyle = "#1a2434"; g.fillRect(x - a, y - 14 - i * 16, a * 2, 18);
    g.fillStyle = tone; g.fillRect(x - a, y - 18 - i * 16, a * 2, 6); g.fillStyle = "#bfb48766"; g.fillRect(x - a * 0.76, y - 18 - i * 16, a * 1.25, 2);
  }
  g.fillStyle = "#324a4399"; for (let j = 0; j < 6; j++) g.fillRect(x - r + 2 * R() * r, y - 40 * R(), 6, 6);
}
function kProp(g, pr, map, R, grp, X, Y) {
  if (!IMG.kenney) return false;
  const k = pr.kind, tint = tintOf(map), px = 4 + (R() < 0.3 ? 1 : 0), flip = R() < 0.5;
  const shade = () => { g.fillStyle = "rgba(4,8,20,.4)"; g.beginPath(); g.ellipse(X + 6, Y - 3, 26, 9, 0, 0, 6.29); g.fill(); };
  let name = null, f = tint;
  if (grp === "plant") {
    if (/dead|ash|stump|log|burnt|reed/.test(k)) return false;
    name = /pine|fir|spruce|cedar/.test(k) ? "tree_pine" : /autumn|gold|apple|maple/.test(k) ? "tree_autumn" : /bush|fern|shrub|hedge/.test(k) ? "tree_bush" : /mushroom|fung/.test(k) ? "mushroom" : /sapling|young/.test(k) ? "tree_young" : ["tree_round", "tree_round", "tree_bush", "tree_pine"][A.hash(k + pr.x) % 4];
  } else if (grp === "rock") {
    if (/bone|skull/.test(k)) return false;
    name = ["rock_grey", "rocks_grey", "rock_grey2", "rocks_grey2"][A.hash(k + pr.x + "," + pr.y) % 4];
    if (/crystal|ice|frost/.test(k)) f = "hue-rotate(170deg) saturate(2) brightness(1.25)"; else if (/obsidian|coal|basalt/.test(k)) f = "brightness(.45) saturate(.4)"; else if (/sand|clay|copper|ore|dirt/.test(k)) name = ["rock_brown", "rocks_brown", "rocks_brown2"][A.hash(k + pr.y) % 3];
  } else if (grp === "wall") name = /wood|fence|palisade|plank/.test(k) ? "fence_post" : "brick";
  else if (grp === "building") name = /burnt|ruin/.test(k) ? "hut_red" : /tent/.test(k) ? "tent_small" : /stall|market/.test(k) ? "stall" : "cottage_small";
  else if (grp === "pool") return false;
  else name = /cross/.test(k) ? "grave_cross" : /grave|tomb|headstone/.test(k) ? "gravestone" : /barrel|keg/.test(k) ? "barrel" : /sign|post/.test(k) ? "sign" : /banner|flag|standard/.test(k) ? "banner_red" : /rail|cart/.test(k) ? "rails" : /pillar|column|statue/.test(k) ? "pillar" : /hive/.test(k) ? "beehive" : /crate|box|chest/.test(k) ? "crate" : null;
  if (!name) return false;
  if (/burnt|ruin/.test(k)) f = "brightness(.45) sepia(.7)";
  shade(); return kDraw(g, name, X, Y + 2, px, f, flip);
}
function paintProp(g, pr, map, R) {
  const k = pr.kind, grp = groupOf(k), X = (pr.x + 0.5) * T * BS, Y = (pr.y + 1) * T * BS, U = T * BS, hue = palette(map.pack).hue;
  if (IMG.obj) {
    const pool = ((OBJ.groups || {})[map.pack.map] || {})[grp === "pool" ? "object" : grp] || [], at = A.hash(k + pr.x + "," + pr.y);
    const mine = pool.length ? [pool[at % pool.length]] : [], ok = mine.concat([k]).find((n) => OBJ.sprites[map.pack.map + "/" + n]) || k;
    const small = /fern|reed|flower|mushroom|well|haystack|barrel|crate|sign|stump|lantern|skull|post|cart|pool|dummy|rack|brazier|nets|drift|shrine/.test(ok), names = mine.concat([k]).concat(grp === "plant" ? (/dead|stump|burnt/.test(k) ? ["dead_tree", "tree"] : ["tree", "pine"]) : grp === "rock" ? ["rock"] : grp === "wall" ? ["wall"] : grp === "building" ? ["house", "hut", "ruined_house"] : []);
    const h = U * (small ? 1.0 : grp === "building" ? 2.0 : grp === "wall" ? 1.1 : grp === "rock" ? 1.05 : 1.7);
    if (OBJ.sprites[map.pack.map + "/" + names.find((n) => OBJ.sprites[map.pack.map + "/" + n])]) { oShade(g, X, Y, U * 0.5); if (oDraw(g, map.pack.map, names, X, Y + 2, h, R() < 0.5)) return; }
  }
  if (kProp(g, pr, map, R, grp, X, Y)) return;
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

// ---------- boss-map landmarks: big set pieces in the four corners (painted once, fire and glow animate on top)
// Kenney tiles for the landmarks they cover; the rest stay painted (fire, lava, crystal, wrecks)
function kLandmark(g, lm, map, R, X, Y, U) {
  if (!IMG.kenney) return false;
  const px = Math.max(3, Math.round((U / (T * BS)) * 4 * 1.25)), tint = tintOf(map), k = lm.kind, tile = 16 * px, burnt = "brightness(.42) sepia(.7) saturate(.7)";
  const shadow = (w) => { if (lm.flat) return; g.fillStyle = "rgba(4,8,20,.45)"; g.beginPath(); g.ellipse(X + 8, Y - 4, w, w * 0.3, 0, 0, 6.29); g.fill(); };
  const many = (names, n, spread, p2) => { for (let i = 0; i < n; i++) kDraw(g, names[i % names.length], X + (i - (n - 1) / 2) * spread + (R() - 0.5) * tile * 0.3, Y - (i % 2) * tile * 0.35, p2 || px, tint, R() < 0.5); };
  switch (k) {
    case "house": shadow(tile * 1.6); return kDraw(g, R() < 0.5 ? "house_red" : (R() < 0.5 ? "house_tall" : "house_grey"), X, Y, px, tint);
    case "ruined_house": shadow(tile * 1.6); kDraw(g, R() < 0.5 ? "house_grey" : "house_red", X, Y, px, burnt); g.fillStyle = "#0d0806"; g.fillRect(X - tile * 0.9, Y - tile * 2.05, tile * 0.7, tile * 0.5); return true;
    case "city_gate": shadow(tile * 2.4); kDraw(g, "tower", X - tile * 2, Y, px, tint); kDraw(g, "tower", X + tile * 2, Y, px, tint); return kDraw(g, "castle_gate", X, Y, px, tint);
    case "wall_seg": return kDraw(g, "castle_wall", X, Y, px, tint);
    case "broken_tower": shadow(tile * 0.8); kDraw(g, "tower", X, Y, Math.round(px * 1.4), tint + " brightness(.8)"); many(["rocks_grey", "rock_grey"], 2, tile * 1.2); return true;
    case "pine": return kDraw(g, map.terrain && map.terrain.feature === "ice" ? "tree_fir" : "tree_pine", X, Y, Math.round(px * 1.4), tint);
    case "great_tree": { shadow(tile * 1.2); const big = Math.round(px * 1.75); kDraw(g, "tree_bush", X - tile * 0.95, Y, px + 1, tint); kDraw(g, "tree_bush", X + tile * 0.95, Y, px + 1, tint, true); return kDraw(g, R() < 0.3 ? "tree_autumn" : "tree_round", X, Y + 4, big, tint); }
    case "grave_cross": many(["grave_cross", "gravestone", "grave_cross", "gravestone", "grave_cross"], 5, tile * 1.05, Math.round(px * 1.3)); return true;
    case "war_banner": many(["banner_red", "banner_red"], 2, tile * 1.3, Math.round(px * 1.3)); return true;
    case "rock": many(["rocks_grey", "rock_grey2", "rocks_grey2"], 3, tile * 0.9, Math.round(px * 1.3)); return true;
    case "hut": shadow(tile); return kDraw(g, R() < 0.5 ? "cottage_small" : "hut_red", X, Y, px * 2, tint);
  }
  return false;
}
function paintLandmark(g, lm, map, R) {
  const U = T * BS * (lm.s || 1), X = lm.px != null ? lm.px : (lm.x + 0.5) * T * BS, Y = lm.py != null ? lm.py : (lm.y + 1.6) * T * BS, hue = palette(map.pack).hue, k = lm.kind;
  const blob = (x, y, rx, ry, c0, c1) => { const gr = g.createRadialGradient(x - rx * 0.3, y - ry * 0.4, 2, x, y, Math.max(rx, ry)); gr.addColorStop(0, c0); gr.addColorStop(1, c1); g.fillStyle = gr; g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, 6.29); g.fill(); };
  const stone = (x, y, w, h, l) => { g.fillStyle = `hsl(${hue} 8% ${l}%)`; g.fillRect(x, y, w, h); g.fillStyle = "#ffffff22"; g.fillRect(x, y, w, 5); g.fillStyle = "#00000040"; g.fillRect(x, y + h - 6, w, 6); };
  if (IMG.obj && OBJ.sprites[map.pack.map + "/" + k]) { if (!lm.flat) oShade(g, X, Y, U * 1.3); if (oDraw(g, map.pack.map, [k], X, Y, U * (/reeds|bone_pile|bonfire|rock/.test(k) ? 1.6 : /wall_seg|grave_cross|war_banner|hut/.test(k) ? 2.2 : 3.2), false)) return; }
  if (kLandmark(g, lm, map, R, X, Y, U)) return;
  g.save();
  if (!lm.flat) { g.fillStyle = "rgba(4,8,20,.5)"; g.beginPath(); g.ellipse(X + 10, Y - 6, U * 1.5, U * 0.45, 0, 0, 6.29); g.fill(); }
  if (k === "house" || k === "hut") {
    const hut = k === "hut", w = U * (hut ? 0.9 : 1.2), h = U * (hut ? 0.7 : 1.0);
    if (hut) { g.strokeStyle = "#2a1c12"; g.lineWidth = 6; for (const d of [-0.7, 0.7]) { g.beginPath(); g.moveTo(X + d * w, Y); g.lineTo(X + d * w, Y - U * 0.5); g.stroke(); } }
    const by = hut ? Y - U * 0.45 : Y;
    g.fillStyle = hut ? "#4a3624" : `hsl(${hue} 14% 34%)`; g.fillRect(X - w, by - h, w * 2, h);
    g.fillStyle = "#00000030"; g.fillRect(X + w * 0.3, by - h, w * 0.7, h);
    g.fillStyle = hut ? "#6a5a34" : `hsl(${(hue + 20) % 360} 38% 24%)`; g.beginPath(); g.moveTo(X - w * 1.2, by - h + 4); g.lineTo(X, by - h - U * 0.75); g.lineTo(X + w * 1.2, by - h + 4); g.fill();
    g.fillStyle = "#f2c46b"; g.fillRect(X - w * 0.6, by - h * 0.65, U * 0.22, U * 0.2); g.fillStyle = "#1a120c"; g.fillRect(X + w * 0.1, by - h * 0.7, U * 0.3, h * 0.7);
  } else if (k === "city_gate") {
    for (const d of [-1, 1]) { stone(X + d * U * 1.15 - U * 0.45, Y - U * 2.4, U * 0.9, U * 2.4, 38); g.fillStyle = `hsl(${hue} 8% 30%)`; for (let i = 0; i < 3; i++) g.fillRect(X + d * U * 1.15 - U * 0.45 + i * U * 0.33, Y - U * 2.6, U * 0.2, U * 0.2); }
    stone(X - U * 0.75, Y - U * 2.0, U * 1.5, U * 0.6, 34);
    g.fillStyle = "#0a0a10"; g.beginPath(); g.moveTo(X - U * 0.7, Y); g.lineTo(X - U * 0.7, Y - U * 1.0); g.arc(X, Y - U * 1.0, U * 0.7, Math.PI, 0); g.lineTo(X + U * 0.7, Y); g.fill();
    g.strokeStyle = "#5a4a3a"; g.lineWidth = 4; for (let i = -2; i <= 2; i++) { g.beginPath(); g.moveTo(X + i * U * 0.25, Y); g.lineTo(X + i * U * 0.25, Y - U * 1.4); g.stroke(); }
    g.fillStyle = `hsl(${(hue + 180) % 360} 55% 32%)`; g.fillRect(X - U * 0.2, Y - U * 1.95, U * 0.4, U * 0.5);
  } else if (k === "wall_seg") {
    stone(X - U * 1.6, Y - U * 1.3, U * 3.2, U * 1.3, 36); g.fillStyle = `hsl(${hue} 8% 33%)`; for (let i = 0; i < 6; i++) g.fillRect(X - U * 1.6 + i * U * 0.58, Y - U * 1.5, U * 0.34, U * 0.24);
    g.strokeStyle = "#00000030"; g.lineWidth = 3; for (let y = 1; y < 5; y++) { g.beginPath(); g.moveTo(X - U * 1.6, Y - y * U * 0.26); g.lineTo(X + U * 1.6, Y - y * U * 0.26); g.stroke(); }
  } else if (k === "pine") {
    const snow = lm.snow; g.fillStyle = "#3a2618"; g.fillRect(X - 6, Y - U * 0.5, 12, U * 0.5);
    for (let i = 0; i < 4; i++) { const yy = Y - U * (0.35 + i * 0.5), ww = U * (0.75 - i * 0.15); g.fillStyle = `hsl(${(hue + 120) % 360} 35% ${16 + i * 5}%)`; g.beginPath(); g.moveTo(X - ww, yy); g.lineTo(X, yy - U * 0.8); g.lineTo(X + ww, yy); g.fill(); if (snow) { g.fillStyle = "#eef5fb"; g.beginPath(); g.moveTo(X - ww * 0.4, yy - U * 0.5); g.lineTo(X, yy - U * 0.8); g.lineTo(X + ww * 0.4, yy - U * 0.5); g.fill(); } }
  } else if (k === "reeds") {
    for (let i = 0; i < 22; i++) { const x = X + (R() - 0.5) * U * 1.6, h = U * (0.5 + R() * 0.7); g.strokeStyle = R() < 0.5 ? "#6a7a3a" : "#4a5a2a"; g.lineWidth = 4; g.beginPath(); g.moveTo(x, Y); g.quadraticCurveTo(x + 6, Y - h * 0.6, x + (R() - 0.5) * 16, Y - h); g.stroke(); if (R() < 0.3) { g.fillStyle = "#5a3a1a"; g.fillRect(x - 3, Y - h - 4, 7, 16); } }
  } else if (k === "rock") {
    for (let i = 0; i < 3; i++) blob(X + (i - 1) * U * 0.55, Y - U * (0.35 + (i === 1 ? 0.2 : 0)), U * (0.5 + R() * 0.2), U * (0.4 + R() * 0.2), `hsl(${hue} 8% ${44 + R() * 10}%)`, `hsl(${hue} 10% 16%)`);
  } else if (k === "mine_mouth") {
    blob(X, Y - U * 0.9, U * 1.6, U * 1.1, `hsl(${hue} 12% 34%)`, `hsl(${hue} 14% 12%)`);
    g.fillStyle = "#06050a"; g.beginPath(); g.moveTo(X - U * 0.55, Y); g.lineTo(X - U * 0.55, Y - U * 0.8); g.arc(X, Y - U * 0.8, U * 0.55, Math.PI, 0); g.lineTo(X + U * 0.55, Y); g.fill();
    g.strokeStyle = "#5a3a1e"; g.lineWidth = 12; g.beginPath(); g.moveTo(X - U * 0.6, Y); g.lineTo(X - U * 0.6, Y - U * 1.25); g.lineTo(X + U * 0.6, Y - U * 1.25); g.lineTo(X + U * 0.6, Y); g.stroke();
  } else if (k === "lighthouse") {
    g.fillStyle = "#d8d0c0"; g.beginPath(); g.moveTo(X - U * 0.4, Y); g.lineTo(X - U * 0.22, Y - U * 2.6); g.lineTo(X + U * 0.22, Y - U * 2.6); g.lineTo(X + U * 0.4, Y); g.fill();
    g.fillStyle = "#8a2a20"; for (let i = 0; i < 3; i++) g.fillRect(X - U * (0.38 - i * 0.06), Y - U * (0.5 + i * 0.75), U * (0.76 - i * 0.12), U * 0.28);
    g.fillStyle = "#2a2a30"; g.fillRect(X - U * 0.3, Y - U * 3.0, U * 0.6, U * 0.4); g.fillStyle = "#ffe8a0"; g.fillRect(X - U * 0.18, Y - U * 2.95, U * 0.36, U * 0.28);
  } else if (k === "bonfire") {
    for (let i = 0; i < 9; i++) { const a = (i / 9) * 6.28; blob(X + Math.cos(a) * U * 0.75, Y - U * 0.3 + Math.sin(a) * U * 0.3, 16, 12, "#8a8478", "#3a3630"); }
    g.strokeStyle = "#4a2c18"; g.lineWidth = 14; for (const d of [-1, 1, 0]) { g.beginPath(); g.moveTo(X - U * 0.5 * d - (d ? 0 : U * 0.5), Y - U * 0.2); g.lineTo(X + U * 0.5 * d + (d ? 0 : U * 0.5), Y - U * 0.5); g.stroke(); }
    blob(X, Y - U * 0.35, U * 0.45, U * 0.2, "#ffcf6a", "#a8300c");
  } else if (k === "great_tree" || k === "dead_tree") {
    const dead = k === "dead_tree";
    g.fillStyle = dead ? "#3c3330" : "#4a3020"; g.beginPath(); g.moveTo(X - U * 0.5, Y); g.quadraticCurveTo(X - U * 0.2, Y - U * 1.4, X - U * 0.25, Y - U * 2.2); g.lineTo(X + U * 0.25, Y - U * 2.2); g.quadraticCurveTo(X + U * 0.2, Y - U * 1.4, X + U * 0.55, Y); g.fill();
    g.strokeStyle = dead ? "#3c3330" : "#4a3020"; g.lineWidth = 12; for (const d of [-1, 1]) { g.beginPath(); g.moveTo(X, Y - U * 0.1); g.quadraticCurveTo(X + d * U * 0.6, Y - U * 0.1, X + d * U * 1.0, Y + 6); g.stroke(); }
    if (dead) { g.lineWidth = 9; for (let i = 0; i < 7; i++) { const sx = X + (R() - 0.5) * U * 0.3, sy = Y - U * (1.6 + R() * 0.5); g.beginPath(); g.moveTo(sx, sy); g.lineTo(sx + (R() - 0.5) * U * 2.2, sy - U * (0.5 + R() * 0.8)); g.stroke(); } blob(X, Y - U * 0.05, U * 1.2, U * 0.3, "#5a6a4888", "#2a3a2000"); }
    else { const leaf = (hue + 100) % 360; for (let i = 0; i < 14; i++) { const a = R() * 6.28, r = R() * U * 0.9; blob(X + Math.cos(a) * r * 1.3, Y - U * 2.6 + Math.sin(a) * r * 0.7, U * (0.45 + R() * 0.25), U * (0.4 + R() * 0.2), `hsl(${leaf} 45% ${34 + R() * 14}%)`, `hsl(${leaf} 55% 14%)`); } }
  } else if (k === "ruined_house") {
    stone(X - U * 1.1, Y - U * 1.3, U * 2.2, U * 1.3, 32);
    g.fillStyle = "#120c0a"; g.fillRect(X - U * 0.25, Y - U * 0.8, U * 0.5, U * 0.8); g.fillRect(X - U * 0.85, Y - U * 1.0, U * 0.35, U * 0.3);
    g.fillStyle = "#2a1a12"; g.beginPath(); g.moveTo(X - U * 1.25, Y - U * 1.25); g.lineTo(X - U * 0.2, Y - U * 2.1); g.lineTo(X + U * 0.3, Y - U * 1.7); g.lineTo(X + U * 0.1, Y - U * 1.25); g.fill();
    g.strokeStyle = "#1a100a"; g.lineWidth = 8; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(X + U * (0.2 + i * 0.22), Y - U * 1.3); g.lineTo(X + U * (0.35 + i * 0.22), Y - U * (1.6 + R() * 0.3)); g.stroke(); }
    for (let i = 0; i < 6; i++) stone(X + U * (0.6 + R() * 0.6), Y - U * (0.1 + R() * 0.2), 20 + R() * 16, 14, 26);
  } else if (k === "broken_tower") {
    stone(X - U * 0.7, Y - U * 2.8, U * 1.4, U * 2.8, 36);
    g.fillStyle = `hsl(${hue} 8% 36%)`; g.beginPath(); g.moveTo(X - U * 0.7, Y - U * 2.8); for (let i = 0; i <= 6; i++) g.lineTo(X - U * 0.7 + i * U * 0.233, Y - U * (2.8 + (i % 2 ? 0.25 : 0) + R() * 0.3)); g.lineTo(X + U * 0.7, Y - U * 2.8); g.fill();
    g.strokeStyle = "#00000033"; g.lineWidth = 3; for (let y = 1; y < 10; y++) { g.beginPath(); g.moveTo(X - U * 0.7, Y - y * U * 0.28); g.lineTo(X + U * 0.7, Y - y * U * 0.28); g.stroke(); }
    g.fillStyle = "#0b0c14"; g.fillRect(X - 10, Y - U * 2.0, 20, U * 0.4); g.fillRect(X - U * 0.2, Y - U * 0.7, U * 0.4, U * 0.7);
    for (let i = 0; i < 7; i++) stone(X + U * (0.75 + R() * 0.6), Y - U * (0.05 + R() * 0.3), 18 + R() * 22, 16, 30);
  } else if (k === "standing_stones") {
    for (let i = 0; i < 6; i++) { const a = (i / 6) * 6.28 + 0.3, x = X + Math.cos(a) * U * 1.1, y = Y - U * 0.4 + Math.sin(a) * U * 0.45, h = U * (1.0 + R() * 0.5); stone(x - 14, y - h, 28, h, 40 + Math.sin(a) * 8); g.fillStyle = "#7ad7c255"; g.fillRect(x - 4, y - h * 0.7, 8, 8); }
  } else if (k === "crystal_spire") {
    for (let i = 0; i < 7; i++) { const x = X + (i - 3) * U * 0.28 + (R() - 0.5) * 10, h = U * (0.9 + (3 - Math.abs(i - 3)) * 0.55 + R() * 0.3), w = U * 0.22; const gr = g.createLinearGradient(x - w, 0, x + w, 0); gr.addColorStop(0, "#dff6ff"); gr.addColorStop(0.5, "#7ec8f0"); gr.addColorStop(1, "#2a5a8a"); g.fillStyle = gr; g.beginPath(); g.moveTo(x - w, Y - 6); g.lineTo(x - w * 0.6, Y - h); g.lineTo(x, Y - h - w * 1.2); g.lineTo(x + w * 0.6, Y - h); g.lineTo(x + w, Y - 6); g.fill(); g.strokeStyle = "#ffffff66"; g.lineWidth = 2; g.stroke(); }
  } else if (k === "lava_vent") {
    g.fillStyle = "#1c1418"; g.beginPath(); g.moveTo(X - U * 1.3, Y); g.lineTo(X - U * 0.35, Y - U * 1.5); g.lineTo(X + U * 0.35, Y - U * 1.5); g.lineTo(X + U * 1.3, Y); g.fill();
    g.strokeStyle = "#ff6a1a"; g.lineWidth = 8; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(X + (R() - 0.5) * U * 0.5, Y - U * 1.45); g.lineTo(X + (R() - 0.5) * U * 1.8, Y - 6); g.stroke(); }
    blob(X, Y - U * 1.5, U * 0.38, U * 0.14, "#ffe08a", "#c0300c");
  } else if (k === "shipwreck") {
    g.fillStyle = "#3a2618"; g.beginPath(); g.moveTo(X - U * 1.4, Y - U * 0.9); g.quadraticCurveTo(X - U * 0.6, Y + 8, X + U * 0.4, Y - 4); g.lineTo(X + U * 1.3, Y - U * 1.1); g.lineTo(X + U * 0.9, Y - U * 0.6); g.lineTo(X - U * 1.0, Y - U * 0.55); g.fill();
    g.strokeStyle = "#20140c"; g.lineWidth = 5; for (let i = 1; i < 6; i++) { g.beginPath(); g.moveTo(X - U * 1.3 + i * U * 0.42, Y - U * 0.6); g.lineTo(X - U * 1.3 + i * U * 0.42, Y - U * 0.1); g.stroke(); }
    g.lineWidth = 12; g.strokeStyle = "#4a321e"; g.beginPath(); g.moveTo(X, Y - U * 0.6); g.lineTo(X + U * 0.4, Y - U * 2.6); g.stroke();
    g.fillStyle = "#c8c0a888"; g.beginPath(); g.moveTo(X + U * 0.38, Y - U * 2.5); g.lineTo(X + U * 1.2, Y - U * 1.9); g.lineTo(X + U * 0.25, Y - U * 1.4); g.fill();
  } else if (k === "grave_cross") {
    for (let i = 0; i < 5; i++) { const x = X + (i - 2) * U * 0.55, y = Y - (i % 2) * U * 0.35, h = U * (0.8 + (i === 2 ? 0.9 : R() * 0.3)); stone(x - 8, y - h, 16, h, 44); stone(x - U * 0.28, y - h * 0.75, U * 0.56, 14, 44); }
    blob(X, Y - 4, U * 1.3, U * 0.2, "#3a2c2088", "#1a100800");
  } else if (k === "war_banner") {
    for (const d of [-0.6, 0.6]) { g.strokeStyle = "#3a2a1c"; g.lineWidth = 9; g.beginPath(); g.moveTo(X + d * U, Y - 4); g.lineTo(X + d * U, Y - U * 2.8); g.stroke();
      g.fillStyle = `hsl(${(hue + 180) % 360} 55% 30%)`; g.beginPath(); g.moveTo(X + d * U + 4, Y - U * 2.7); g.lineTo(X + d * U + U * 0.75, Y - U * 2.6); g.lineTo(X + d * U + U * 0.6, Y - U * 1.9); g.lineTo(X + d * U + U * 0.75, Y - U * 1.5); g.lineTo(X + d * U + 4, Y - U * 1.6); g.fill();
      g.fillStyle = "#e0c060"; g.beginPath(); g.arc(X + d * U + U * 0.38, Y - U * 2.15, 9, 0, 6.29); g.fill(); }
    for (let i = 0; i < 5; i++) stone(X - U * 0.9 + R() * U * 1.8, Y - U * (0.1 + R() * 0.2), 22, 12, 30);
  } else if (k === "bone_pile") {
    for (let i = 0; i < 26; i++) { const x = X + (R() - 0.5) * U * 2.2, y = Y - R() * U * 0.6 * (1 - Math.abs(x - X) / (U * 1.2)); g.strokeStyle = "#d8d0b8"; g.lineWidth = 6; g.beginPath(); const a = R() * 3.14; g.moveTo(x - Math.cos(a) * 14, y - Math.sin(a) * 6); g.lineTo(x + Math.cos(a) * 14, y + Math.sin(a) * 6); g.stroke(); }
    blob(X, Y - U * 0.85, U * 0.45, U * 0.38, "#efe8d4", "#9a9078"); g.fillStyle = "#1a1210"; g.beginPath(); g.arc(X - 12, Y - U * 0.9, 8, 0, 6.29); g.arc(X + 12, Y - U * 0.9, 8, 0, 6.29); g.fill();
  }
  g.restore();
}
// ---------- the scenery frame round the field, like Avalon-17's horizon and parapet
const FRAME_SET = {
  cracks: { back: "hills", top: ["ruined_house", "house", "dead_tree", "city_gate", "house", "ruined_house", "bonfire", "house"], low: ["dead_tree", "rock", "ruined_house"], side: ["dead_tree", "rock"], smoke: 1 },
  stream: { back: "mountains", top: ["great_tree", "pine", "great_tree", "standing_stones", "pine", "great_tree", "house"], low: ["pine", "great_tree", "rock"], side: ["pine", "great_tree"] },
  swamp: { back: "hills", top: ["dead_tree", "hut", "reeds", "dead_tree", "reeds", "hut", "dead_tree"], low: ["reeds", "dead_tree", "reeds"], side: ["reeds", "dead_tree"], mist: 1 },
  rails: { back: "cliffs", top: ["rock", "crystal_spire", "mine_mouth", "rock", "broken_tower", "mine_mouth", "rock"], low: ["rock", "crystal_spire"], side: ["rock"] },
  graves: { back: "abbey", top: ["grave_cross", "dead_tree", "broken_tower", "city_gate", "grave_cross", "broken_tower", "dead_tree"], low: ["grave_cross", "rock", "dead_tree"], side: ["dead_tree", "rock"], mist: 1 },
  river: { back: "hills", top: ["hut", "shipwreck", "reeds", "lighthouse", "hut", "shipwreck", "reeds"], low: ["reeds", "rock", "shipwreck"], side: ["reeds", "rock"], mist: 1 },
  ramparts: { back: "castle", top: ["wall_seg", "broken_tower", "wall_seg", "city_gate", "wall_seg", "broken_tower", "war_banner"], low: ["rock", "war_banner", "wall_seg"], side: ["rock", "war_banner"] },
  ice: { back: "peaks", top: ["pine", "crystal_spire", "war_banner", "pine", "broken_tower", "crystal_spire", "pine"], low: ["rock", "crystal_spire", "pine"], side: ["pine", "rock"], snow: 1 },
  lava: { back: "volcano", top: ["rock", "lava_vent", "bone_pile", "dead_tree", "lava_vent", "rock", "bone_pile"], low: ["rock", "lava_vent", "rock"], side: ["rock"], smoke: 1 },
  lake: { back: "isle", top: ["great_tree", "standing_stones", "broken_tower", "crystal_spire", "great_tree", "house", "great_tree"], low: ["reeds", "great_tree", "rock"], side: ["great_tree", "reeds"], mist: 1 },
};
function paintFrame(g, map, ter, R, MW, MH, U, part) {
  const set = FRAME_SET[ter.feature] || FRAME_SET.stream, gc = GROUND[ter.ground] || GROUND.meadow, hue = palette(map.pack).hue;
  const top = (A.FRAME_TOP || 4) * U, low = MH - (A.FRAME_BOTTOM || 3) * U;
  const piece = (kind, px, py, s, extra) => paintLandmark(g, { kind, px, py, s, snow: set.snow, flat: true, ...extra }, map, R);
  if (part === "back") {
    // far distance: sky glow and the chapter's silhouette (peaks, a volcano, castle towers, the abbey)
    const sky = g.createLinearGradient(0, 0, 0, top); sky.addColorStop(0, LIGHT[ter.light] ? LIGHT[ter.light][2] : "#101820"); sky.addColorStop(1, gc[0]);
    g.fillStyle = sky; g.fillRect(0, 0, MW, top);
    const far = `hsl(${hue} 14% 16%)`, mid = `hsl(${hue} 12% 22%)`;
    const ridge = (col, base, amp, step) => { g.fillStyle = col; g.beginPath(); g.moveTo(0, base); for (let x = 0; x <= MW; x += step) g.lineTo(x, base - amp * (0.4 + 0.6 * Math.abs(Math.sin(x / 377 + R() * 0.6)))); g.lineTo(MW, base); g.closePath(); g.fill(); };
    if (set.back === "peaks" || set.back === "mountains") { ridge(far, top * 0.8, top * 0.7, 120); if (set.back === "peaks") { g.fillStyle = "#eef5fb"; for (let x = 60; x < MW; x += 240 + R() * 120) { g.beginPath(); g.moveTo(x - 40, top * 0.3); g.lineTo(x, top * 0.12); g.lineTo(x + 40, top * 0.3); g.fill(); } } }
    else if (set.back === "volcano") { ridge(far, top * 0.85, top * 0.35, 160); for (const vx of [MW * 0.28, MW * 0.74]) { g.fillStyle = "#1c1214"; g.beginPath(); g.moveTo(vx - 360, top * 0.9); g.lineTo(vx - 70, top * 0.12); g.lineTo(vx + 70, top * 0.12); g.lineTo(vx + 360, top * 0.9); g.fill(); g.strokeStyle = "#ff5a1a"; g.lineWidth = 7; for (let i = 0; i < 4; i++) { g.beginPath(); g.moveTo(vx + (R() - 0.5) * 100, top * 0.14); g.quadraticCurveTo(vx + (R() - 0.5) * 300, top * 0.5, vx + (R() - 0.5) * 600, top * 0.88); g.stroke(); } const gl = g.createRadialGradient(vx, top * 0.1, 4, vx, top * 0.1, 140); gl.addColorStop(0, "#ffb04a99"); gl.addColorStop(1, "#ff400000"); g.fillStyle = gl; g.fillRect(vx - 140, 0, 280, 200); } }
    else if (set.back === "castle" || set.back === "abbey") { ridge(far, top * 0.85, top * 0.3, 140); for (let x = 80; x < MW; x += 300 + R() * 160) { const h = top * (0.45 + R() * 0.35), w = 60 + R() * 50; g.fillStyle = mid; g.fillRect(x, top * 0.85 - h, w, h); if (set.back === "abbey") { g.beginPath(); g.moveTo(x - 8, top * 0.85 - h); g.lineTo(x + w / 2, top * 0.85 - h - 70); g.lineTo(x + w + 8, top * 0.85 - h); g.fill(); g.fillStyle = "#ffd88a55"; g.fillRect(x + w / 2 - 6, top * 0.85 - h + 20, 12, 22); } else for (let i = 0; i < 3; i++) g.fillRect(x + i * w / 2.5, top * 0.85 - h - 16, w / 5, 16); } }
    else if (set.back === "cliffs") { ridge(mid, top * 0.95, top * 0.85, 70); }
    else if (set.back === "isle") { ridge(far, top * 0.75, top * 0.2, 200); for (let x = 200; x < MW; x += 520) { g.fillStyle = "#c8d4e4"; g.fillRect(x, top * 0.2, 26, top * 0.5); g.beginPath(); g.moveTo(x - 6, top * 0.2); g.lineTo(x + 13, top * 0.05); g.lineTo(x + 32, top * 0.2); g.fill(); } }
    else ridge(far, top * 0.85, top * 0.4, 150);
    // the near band of the horizon: ground darkening to the frame, then the chapter's houses, gates, trees
    const band = g.createLinearGradient(0, top * 0.55, 0, top); band.addColorStop(0, gc[0] + "00"); band.addColorStop(1, gc[0]); g.fillStyle = band; g.fillRect(0, top * 0.55, MW, top * 0.45);
    let x = U * 0.9, i = Math.floor(R() * 3);
    while (x < MW - U * 0.5) { const k = set.top[i++ % set.top.length], s = k === "city_gate" || k === "lighthouse" || k === "mine_mouth" ? 0.95 : 0.7 + R() * 0.2; piece(k, x, top - 6 + R() * 8, s); x += U * (k === "wall_seg" ? 2.6 : k === "city_gate" ? 2.8 : 1.9) * s + R() * U * 0.6; }
    if (set.smoke || set.mist) for (let j = 0; j < 14; j++) { const gx = R() * MW, gy = top * (0.4 + R() * 0.5), r = 60 + R() * 120, gl = g.createRadialGradient(gx, gy, 2, gx, gy, r); gl.addColorStop(0, set.smoke ? "#40303022" : "#dfe8e422"); gl.addColorStop(1, "#00000000"); g.fillStyle = gl; g.fillRect(gx - r, gy - r, r * 2, r * 2); }
    // a soft seam where the frame meets the field
    const seam = g.createLinearGradient(0, top - 10, 0, top + U * 0.6); seam.addColorStop(0, "#00000055"); seam.addColorStop(1, "#00000000"); g.fillStyle = seam; g.fillRect(0, top - 10, MW, U * 0.6 + 10);
    return;
  }
  // front: the near side of the field, darker and cut by the screen edge, and the side borders
  const fade = g.createLinearGradient(0, low - U * 0.5, 0, MH); fade.addColorStop(0, gc[0] + "00"); fade.addColorStop(0.35, gc[0] + "cc"); fade.addColorStop(1, "#05070a"); g.fillStyle = fade; g.fillRect(0, low - U * 0.5, MW, MH - low + U * 0.5);
  const field = g, near = document.createElement("canvas"); near.width = MW; near.height = MH; g = near.getContext("2d");   // painted apart, darkened once
  let x = U * 0.6, i = Math.floor(R() * 3);
  while (x < MW) { const k = set.low[i++ % set.low.length], s = 0.85 + R() * 0.3; piece(k, x, MH - U * (0.2 + R() * 0.6), s); x += U * (1.4 + R() * 0.9) * s; }
  for (const side of [0, 1]) for (let y = top + U * 0.8; y < low; y += U * (1.3 + R() * 0.5)) {
    const ty = Math.floor(y / U); if (side && map.gate && map.gate.x >= 0 && ty >= map.gate.y0 - 2 && ty <= map.gate.y1 + 1) continue;
    piece(set.side[Math.floor(R() * set.side.length)], side ? MW - U * 0.35 : U * 0.35, y + U * 0.6, 0.6 + R() * 0.15);
  }
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = "source-atop"; g.fillStyle = "rgba(0,0,0,.38)"; g.fillRect(0, 0, MW, MH);
  field.drawImage(near, 0, 0);
}

// live part of each landmark, drawn every frame in view pixels
function landmarkFx(map, cx, cy, t) {
  for (const lm of map.corners || []) {
    const X = (lm.x + 0.5) * T - cx, Y = (lm.y + 1.6) * T - cy;
    if (X < -60 || Y < -80 || X > VW + 60 || Y > VH + 40) continue;
    const k = lm.kind;
    if (k === "bonfire" || k === "ruined_house" || k === "lava_vent") {
      const top = k === "lava_vent" ? Y - T * 1.5 : k === "ruined_house" ? Y - T * 1.0 : Y - T * 0.4, big = k === "bonfire" ? 1 : 0.7;
      const gl = ctx.createRadialGradient(X, top, 2, X, top, 34 * big); gl.addColorStop(0, `rgba(255,170,60,${0.35 + 0.1 * Math.sin(t * 9)})`); gl.addColorStop(1, "rgba(255,90,20,0)");
      ctx.fillStyle = gl; ctx.fillRect(X - 40, top - 40, 80, 80);
      for (let i = 0; i < 9; i++) { const ph = (t * 1.6 + i / 9) % 1, sx = X + Math.sin(i * 7.3 + t * 3) * 5 * big, sy = top - ph * 22 * big; ctx.fillStyle = ph < 0.4 ? "#fff1a8" : ph < 0.7 ? "#ff9a2a" : "#c0300c88"; const z = (1 - ph) * 4 * big + 1; ctx.fillRect(sx - z / 2, sy - z, z, z * 1.4); }
      for (let i = 0; i < 4; i++) { const ph = (t * 0.5 + i / 4) % 1; ctx.fillStyle = `rgba(80,70,70,${0.3 * (1 - ph)})`; ctx.beginPath(); ctx.arc(X + Math.sin(t + i) * 6 + ph * 6, top - 20 - ph * 30, 3 + ph * 6, 0, 7); ctx.fill(); }
    } else if (k === "crystal_spire" || k === "standing_stones") {
      const gl = ctx.createRadialGradient(X, Y - T, 2, X, Y - T, 30); gl.addColorStop(0, k === "crystal_spire" ? `rgba(150,220,255,${0.25 + 0.15 * Math.sin(t * 2)})` : `rgba(120,230,200,${0.15 + 0.1 * Math.sin(t * 1.5)})`); gl.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = gl; ctx.fillRect(X - 34, Y - T - 34, 68, 68);
      for (let i = 0; i < 4; i++) { const ph = (t * 0.4 + i / 4) % 1; ctx.fillStyle = `rgba(220,245,255,${1 - ph})`; ctx.fillRect(X + Math.sin(i * 5 + t) * 14, Y - T * 0.5 - ph * 30, 1.5, 1.5); }
    } else if (k === "great_tree" || k === "dead_tree") {
      for (let i = 0; i < 5; i++) { const ph = (t * 0.25 + i / 5) % 1; ctx.fillStyle = k === "great_tree" ? "#9fcf6acc" : "#9a8a70aa"; ctx.fillRect(X - 18 + i * 9 + Math.sin(t * 2 + i) * 6, Y - T * 2.6 + ph * T * 2.6, 2, 1.5); }
    } else if (k === "grave_cross" || k === "bone_pile" || k === "shipwreck") {
      for (let i = 0; i < 3; i++) { const ph = (t * 0.3 + i / 3) % 1; ctx.fillStyle = `rgba(170,200,230,${0.18 * Math.sin(ph * 3.14)})`; ctx.beginPath(); ctx.ellipse(X - 20 + ph * 40, Y - 6 - i * 4, 12, 4, 0, 0, 7); ctx.fill(); }
    } else if (k === "war_banner") {
      ctx.fillStyle = "#e0c06033"; for (const d of [-0.6, 0.6]) ctx.fillRect(X + d * T + 1, Y - T * 2.7 + Math.sin(t * 3 + d) * 1, T * 0.7 * (0.9 + 0.1 * Math.sin(t * 4 + d)), 2);
    }
  }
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
const keyOf = (e) => { const m = /^(?:Key([A-Z])|(?:Digit|Numpad)([0-9]))$/.exec(e.code || ""); return m ? (m[1] || m[2]).toLowerCase() : e.key.toLowerCase(); };   // by place on the keyboard: Telex turns a w into ư
addEventListener("keydown", (e) => { const k = keyOf(e); if (!keys[k]) pressed[k] = true; keys[k] = true; if ([" ", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(k)) e.preventDefault(); });
addEventListener("keyup", (e) => { keys[keyOf(e)] = false; });
addEventListener("blur", () => { keys = {}; });   // the release of a key is never heard from another window
const forget = () => { for (const k in pressed) delete pressed[k]; };   // a key tapped on one screen must not act on the next
const hit = (k) => { const v = pressed[k]; pressed[k] = false; return v; };

function frame(now) {
  const dt = Math.min(0.05, (now - last) / 1000 || 0); last = now;
  if (world) step(dt);
  requestAnimationFrame(frame);
}
let sceneWas = "", saveAt = 0;
function step(dt) {
  const w = world, p = w.player;
  if (w.scene !== sceneWas) { sceneWas = w.scene; forget(); }
  if (w.scene === "play" && w.time - saveAt > 5 || w.time < saveAt) { saveAt = w.time; store(); }
  if (!dialog && w.scene !== "legend" && w.scene !== "cleared" && hit("escape")) { if (w.scene === "dead") A.respawn(w); store(); menu(); return; }   // back to the map list: visit a village, choose another stage
  if (hit("p") && w.scene === "play" && !dialog) { w.paused = !w.paused; w.toast = ""; w.toastAt = 0; }
  if (w.paused) { w.toast = "Tạm dừng. P: chơi tiếp · Esc: về bản đồ"; forget(); hud(); return; }
  if (w.scene === "play" && !dialog) {
    const input = { x: (keys.d || keys.arrowright ? 1 : 0) - (keys.a || keys.arrowleft ? 1 : 0), y: (keys.s || keys.arrowdown ? 1 : 0) - (keys.w || keys.arrowup ? 1 : 0),
      attack: [hit("j"), hit(" "), keys.j, keys[" "]].some(Boolean), dash: hit("k") || hit("shift"), potion: hit("q") };
    A.tick(w, input, dt); if (w.scene !== sceneWas) { sceneWas = w.scene; forget(); }   // at once: a key pressed after the fall is meant for the new screen
    if (hit("e")) { const n = A.nearNpc(w); if (n) openDialog(n); }
  } else if (dialog) {
    if (hit("e") || hit("enter") || hit(" ")) nextLine();
    if (hit("escape")) closeDialog();
    if (dialog && dialog.service) { for (const [k, act] of [["1", dialog.a1], ["2", dialog.a2]]) if (act && hit(k)) { const was = JSON.stringify([w.game.gold, w.game.potions, w.game.weapon]); A.interact(w, dialog.npc, act); store(); showService(dialog.npc, was === JSON.stringify([w.game.gold, w.game.potions, w.game.weapon])); break; } }
  } else if (w.scene === "dead" && hit("r")) { A.respawn(w); store(); }
  else if ((w.scene === "legend" || w.scene === "cleared") && legendAt && performance.now() - legendAt > 700 && (hit("enter") || hit("e"))) { goNext(); return; }   // w is the old map from here on: going on would show its panel again over the new one
  if (w.scene !== "play" && !dialog) w.time += dt;   // the fall is seen to its end
  if (w.scene === "legend" && !w.endAt) w.endAt = performance.now();
  if ((w.scene === "legend" && performance.now() - w.endAt > 1300 || w.scene === "cleared") && !legendAt) { legendAt = performance.now(); pressed.enter = pressed.e = false; store(); showLegend(); }
  draw(dt); hud();
}

function draw(dt) {
  const w = world, map = w.map, p = w.player, pal = palette(map.pack), t = w.time;
  L17E.age = t * 1000;
  const cx = Math.round(Math.max(0, Math.min(A.W * T - VW, p.x - VW / 2))), cy = Math.round(Math.max(0, Math.min(A.H * T - VH, p.y - VH / 2 - Math.max(0, 10.5 * T - p.y) * 0.7)));   // near the top edge the view looks up: mill, chimneys and volcano stand there
  ctx.setTransform(S, 0, 0, S, 0, 0); ctx.imageSmoothingEnabled = false;
  if ((IMG.fields || !ART) && (!KEN || IMG.kenney) && (!OBJ || IMG.obj) && (!ANIM || IMG.anim) && (!bgPic(map.stage) || (bgPic(map.stage).done && !bgPic(map.stage).wait)) && (!BG || BG.map !== map)) BG = { map, pic: backdrop(map) };
  const bg = BG && BG.map === map && BG.pic;
  const painted = bg ? true : field(map, cx, cy);
  const made = bg && !!MADE[map.stage]; if (made) madeWater(map, cx, cy, t);
  if (bg) { ctx.save(); ctx.imageSmoothingEnabled = true; ctx.drawImage(bg, cx * BS, cy * BS, VW * BS, VH * BS, 0, 0, VW, VH); ctx.restore(); }
  if (bg && !made) moveScene(map, bg, cx, cy, t);
  if (!painted) { ctx.fillStyle = pal.ground; ctx.fillRect(0, 0, VW, VH); }
  ctx.globalAlpha = painted ? 0.4 : 1;
  for (let ty = Math.floor(cy / T); ty <= (cy + VH) / T; ty++) for (let tx = Math.floor(cx / T); tx <= (cx + VW) / T; tx++) {
    const x = tx * T - cx, y = ty * T - cy, h = A.hash(tx + "," + ty);
    if (!bg && map.kind === "story" && tx <= A.CAMP_W && ty > 4 && ty < A.H - 4) { ctx.fillStyle = pal.camp; ctx.fillRect(x, y, T, T); }
    else if (!painted && h % 5 === 0) { ctx.fillStyle = pal.ground2; ctx.fillRect(x + (h % 11), y + (h % 7), 3, 2); }
    ctx.globalAlpha = 1;
    if (!bg && (tx === 0 || ty === 0 || tx === A.W - 1 || ty === A.H - 1) && !(tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1)) { ctx.fillStyle = pal.wall; ctx.fillRect(x, y, T, T); }
    if (tx === map.gate.x && ty >= map.gate.y0 && ty <= map.gate.y1 && !map.gate.open) { ctx.fillStyle = "#7a5a2e"; ctx.fillRect(x + 5, y, 6, T); }
    ctx.globalAlpha = painted ? 0.4 : 1;
  }
  ctx.globalAlpha = 1;
  // everything that stands up is drawn from the back to the front, by where it touches the ground
  const stand = [], add = (y, f) => stand.push({ y, f }), veil = (x, y, w, h) => Math.abs(p.x - x) < w / 2 && p.y + 7 < y && p.y > y - h ? 0.55 : 1;   // what hides Cai is seen through
  if (made) madeStand(map, cx, cy, t, p, add, veil);
  for (const a of map.anim || []) add(a.y - 0.6, () => { ctx.globalAlpha = veil(a.x, a.y, a.h, a.h); animFx(map, cx, cy, t, a); ctx.globalAlpha = 1; });
  for (const o of (bg && map.tall) || []) if (o.x > cx - 50 && o.x < cx + VW + 50 && o.base > cy - 10 && o.base < cy + VH + 60) add(o.base, () => { ctx.globalAlpha = 1; const v = veil(o.x, o.base, o.n > 4 ? 44 : 20, o.n > 4 ? 50 : 26);
    if (v < 1) { ctx.globalAlpha = v; } ctx.imageSmoothingEnabled = true; ctx.drawImage(o.s, o.X / BS - cx, o.Y / BS - cy, o.n * T, o.n * T); ctx.imageSmoothingEnabled = false; ctx.globalAlpha = 1; });
  if (!bg) for (const pr of map.props) if (pr.x * T > cx - T && pr.x * T < cx + VW && pr.y * T > cy - T && pr.y * T < cy + VH) drawProp(pr, cx, cy, pal);
  const names = [];
  for (const n of map.npcs) add(n.y + 6, () => {
    const art = { lead: [25, 22], chest: [24, 13], market: [3, 20, "hue-rotate(160deg)"], smith: [19, 20] }[n.id] || [[0, 19, "hue-rotate(125deg) saturate(.6)"], [0, 17, "hue-rotate(235deg) saturate(.7) brightness(1.1)"], [0, 18, "hue-rotate(25deg) saturate(.45) brightness(.85)"]][+n.id.slice(4) % 3 || 0];
    if (!painted_(n, map, cx, cy, n.x > p.x) && !sprite(art[0], n.x - cx, n.y - cy + 6, art[1], n.x > p.x ? -1 : 1, art[2])) drawPerson(n, cx, cy, n.service ? "#8a6a3a" : n.id === "lead" ? "#5d3f6e" : "#3f5d4e", t);
    names.push(() => { const x = Math.max(16, n.x - cx), y = n.y - cy - (n.id === "chest" ? 10 : 20);   // names over the people who matter, so the real market is found among the painted stalls
      if (n.service || n.id === "lead") { ctx.font = "600 5px system-ui,sans-serif"; ctx.textAlign = "center"; ctx.lineWidth = 1.4; ctx.strokeStyle = "rgba(0,0,0,.8)"; ctx.strokeText(n.name, x, y); ctx.fillStyle = "#f4dca0"; ctx.fillText(n.name, x, y); ctx.textAlign = "start"; } });
  });
  for (const z of map.hazards) {   // the ring is where it lands, the growing disc is when
    const x = z.x - cx, y = z.y - cy, warn = z.t < z.arm; ctx.fillStyle = warn ? "rgba(255,60,40,.22)" : "rgba(255,150,60,.4)"; ctx.beginPath(); ctx.arc(x, y, z.r, 0, 7); ctx.fill();
    if (warn) { ctx.fillStyle = "rgba(255,60,40,.3)"; ctx.beginPath(); ctx.arc(x, y, z.r * z.t / z.arm, 0, 7); ctx.fill(); }
    ctx.strokeStyle = "rgba(20,0,0,.75)"; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(x, y, z.r, 0, 7); ctx.stroke(); ctx.strokeStyle = warn ? "#ffe08a" : "#ff8a5a"; ctx.lineWidth = 0.8; ctx.stroke(); ctx.lineWidth = 1;
  }
  for (const m of map.mobs) add(m.y + (m.alive ? m.minion ? 4 : 5 + (m.kind % 4) : 0), () => {
    if (!m.alive) { fallen(m, (map.pack.monsters[m.kind] || {}).sprite, m.x - cx, m.y - cy + 5 + (m.kind % 4), 17 + (m.kind % 4) * 1.5, m.x > p.x ? -1 : 1, 0.7); return; }
    m.seen = t; if (m.flags.under) return;
    const hue = A.hash(m.name) % 360, r = m.minion ? 4 : 5 + (m.kind % 4);
    if (m.flags.hidden && Math.hypot(m.x - p.x, m.y - p.y) > 40) { ctx.globalAlpha = 0.25; }
    const look = (map.pack.monsters[m.kind] || {}).sprite, bob = Math.sin(t * 6 + m.x) * 0.6;
    if (look == null || !(rigged(m, look, m.x - cx, m.y - cy + r, m.minion ? 13 : 17 + (m.kind % 4) * 1.5, m.x > p.x ? -1 : 1, m.flags.shell ? "grayscale(1)" : "", { cast: m.cast > 0 ? m.cast : 0, skill: m.mech[0], swing: m.hit > 0.85 }) || sprite(look, m.x - cx, m.y - cy + r + bob, m.minion ? 12 : 15 + (m.kind % 4) * 1.5, m.x > p.x ? -1 : 1, m.flags.shell ? "grayscale(1)" : m.cast > 0 ? "brightness(1.6)" : "")))
      drawBody(m, cx, cy, m.flags.shell ? "#9aa" : `hsl(${hue} 45% ${m.cast > 0 ? 70 : 48}%)`, r, t);
    ctx.globalAlpha = 1;
    guards(m, m.x - cx, m.y - cy - 2, 11, t);
    if (m.hp < m.hpMax) { ctx.fillStyle = "#300"; ctx.fillRect(m.x - cx - 6, m.y - cy - r - 5, 12, 2); ctx.fillStyle = "#e33"; ctx.fillRect(m.x - cx - 6, m.y - cy - r - 5, 12 * Math.max(0, m.hp / m.hpMax), 2); }
    m.cast = (m.cast || 0) - dt;
  });
  const b = map.boss;
  add(b.y + 12, () => {
  if (!b.alive && map.kind === "boss") fallen(b, map.pack.bossSprite || 20, b.x - cx, b.y - cy + 12, 42, b.x > p.x ? -1 : 1, 1.3, true);
  if (b.alive) { b.seen = t; if (b.cast > 0) { b.cast -= dt; ctx.fillStyle = "#ffdf6a"; ctx.font = "700 9px system-ui,sans-serif"; ctx.fillText("!", b.x - cx - 1.5, b.y - cy - 35); }
    guards(b, b.x - cx, b.y - cy - 6, 21, t); if (!rigged(b, map.pack.bossSprite || 20, b.x - cx, b.y - cy + 12, 42, b.x > p.x ? -1 : 1, b.phase > 1 ? `saturate(${1 + b.phase * 0.3})` : "", { boss: true, cast: b.cast > 0 ? b.cast : 0, skill: b.next, swing: b.hit > 0.8 && !(b.wind > 0) }) && !sprite(map.pack.bossSprite || 20, b.x - cx, b.y - cy + 12, 40, b.x > p.x ? -1 : 1, b.phase > 1 ? `saturate(${1 + b.phase * 0.3}) brightness(${1 + (b.phase - 1) * 0.12})` : "")) drawBody(b, cx, cy, `hsl(${A.hash(b.name) % 360} 50% ${30 + b.phase * 8}%)`, 11, t); ctx.fillStyle = "#f0c44c"; ctx.fillRect(b.x - cx - 6, b.y - cy - 32, 12, 3); }
  });
  const shots = () => { for (const s of map.shots) { ctx.fillStyle = "#ffd27a"; ctx.fillRect(s.x - cx - 1, s.y - cy - 1, 3, 3); } };
  // Cai
  add(p.y + 7, () => {
  const blink = p.inv > 0 && !p.dead && Math.floor(t * 20) % 2;
  if (!blink && !rigged(p, 0, p.x - cx, p.y - cy + 7, 22, p.face.x < 0 ? -1 : 1, p.statuses.freeze ? "hue-rotate(180deg) brightness(1.3)" : "", { swing: p.swing > 0, dash: p.dash > 0 }) && !sprite(0, p.x - cx, p.y - cy + 7, 21, p.face.x < 0 ? -1 : 1, p.statuses.freeze ? "hue-rotate(180deg) brightness(1.3)" : "")) drawPerson(p, cx, cy, p.statuses.freeze ? "#9cd" : "#2f5f9e", t);
  });
  stand.sort((a, b) => a.y - b.y); for (const o of stand) o.f();
  landmarkFx(map, cx, cy, t); if (made) madeAir(map, cx, cy, t); shots(); for (const f of names) f();
  if (p.swing > 0) { ctx.strokeStyle = "#f6f0d8"; ctx.beginPath(); ctx.arc(p.x - cx + p.face.x * 8, p.y - cy + p.face.y * 8, 10, Math.atan2(p.face.y, p.face.x) - 1, Math.atan2(p.face.y, p.face.x) + 1); ctx.stroke(); }
  if (p.marked) { ctx.fillStyle = "#f33"; ctx.fillText("!", p.x - cx - 1, p.y - cy - 12); }
  // effects from the packs
  for (const f of map.fx) { if (!drawFx(f, dt, cx, cy, /hit-spark/.test(f.name) ? 0.45 : /^ui\//.test(f.name) ? 0.8 : 0.65)) f.t = 9; }   // small enough to see the fighters
  for (const k of live.keys()) if (!map.fx.includes(k) && !k.ambient) live.delete(k);
  ambience(dt, cx, cy);
  if (p.statuses.blind) { const g = ctx.createRadialGradient(p.x - cx, p.y - cy, 20, p.x - cx, p.y - cy, 90); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.95)"); ctx.fillStyle = g; ctx.fillRect(0, 0, VW, VH); }
}
// a body that has just died falls and fades instead of vanishing
function fallen(m, look, x, y, h, dir, secs, boss) {
  const age = world.time - (m.seen === undefined ? -9 : m.seen); if (look == null || age > secs) return;
  ctx.globalAlpha = Math.max(0, Math.min(1, (secs - age) / 0.3)); rigged(m, look, x, y, h, dir, "", { boss }); ctx.globalAlpha = 1;
}
// what protects a monster or boss right now: a player who sees it can wait or walk round
function guards(m, x, y, r, t) {
  const f = m.flags; ctx.save();
  if (f.shell) { ctx.strokeStyle = "#dfe6ee"; ctx.fillStyle = "rgba(190,205,220,.25)"; ctx.lineWidth = 1.6; ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fill(); ctx.stroke(); }
  if (f.reflect) { ctx.strokeStyle = "#8ef0ff"; ctx.lineWidth = 1.4; ctx.beginPath(); for (let i = 0; i <= 24; i++) { const a = i * Math.PI / 12 + t * 2, q = r * (i % 2 ? 1.15 : 0.92); ctx.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } ctx.stroke(); }
  if (f.shield) { const a = m.guard < 0 ? Math.PI : 0; for (const [c, w] of [["#1b2a38", 4], ["#bfe0ff", 2.2]]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.beginPath(); ctx.arc(x, y, r, a - 1, a + 1); ctx.stroke(); } }
  if (m.fuse !== undefined && m.fuse > 0) { ctx.strokeStyle = Math.floor(t * 14) % 2 ? "#fff0a0" : "#ff4030"; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.arc(x, y + 2, 36, 0, 7); ctx.stroke(); }
  ctx.restore();
}
let amb = null;
function ambience(dt, cx, cy) {
  const a = world.map.pack.ambience;
  if (!a) return;
  if (!amb || amb.map !== world.map) {
    amb = { map: world.map, critters: [0, 1, 2].map((i) => ({ name: a.critter, x: (9 + i * 9) * T, y: (4 + i * 8) * T, ambient: true, once: false })) };
  }
  for (const c of amb.critters) if (Math.abs(c.x - cx - 160) < 260 && Math.abs(c.y - cy - 90) < 160) drawFx(c, dt, cx, cy, 0.5);
  weather(ctx, a.weather, dt, cx, cy, world.time);
}
// The store paints its weather for games seen from the side: each has a floor of its own (a heap of leaves, a snowdrift, a strip of grass)
// and a dark sky behind. Seen from above only what is in the air is right, so the front layer is used, down to the row where its floor begins.
const AIR = { "falling-leaves": 158, fireflies: 142, rain: 158, snow: 164, blizzard: 158, storm: 152, aurora: 180, "shooting-stars": 160, "god-rays": 180 }, SKY = {};
function weather(g, name, dt, cx, cy, t) {
  const kind = String(name).replace("weather/", ""), W = 320, H = 180; g.save();
  if (kind === "fog" || kind === "clouds") {   // banks of mist drifting over the ground, fixed to the land and not to the screen
    for (let i = 0; i < 9; i++) {
      const r = 60 + (i * 37) % 45, sx = W + 2 * r, sy = H + 2 * r, x = ((((i * 131 + t * (5 + i % 4 * 2) - cx) % sx) + sx) % sx) - r, y = ((((i * 83 + Math.sin(t / 7 + i) * 8 - cy) % sy) + sy) % sy) - r;
      const m = g.createRadialGradient(x, y, 0, x, y, r); m.addColorStop(0, "rgba(214,222,232,.17)"); m.addColorStop(0.55, "rgba(214,222,232,.09)"); m.addColorStop(1, "rgba(214,222,232,0)");
      g.fillStyle = m; g.fillRect(x - r, y - r, 2 * r, 2 * r);
    }
  }
  if (kind === "god-rays") {   // soft slanting light, from edge to edge
    g.globalCompositeOperation = "lighter";
    for (let i = 0; i < 4; i++) { const x = -70 + i * 105 + Math.sin(t / 5 + i * 2) * 10, w = 26 + i % 3 * 12, m = g.createLinearGradient(x, 0, x + w, -w * 0.5); m.addColorStop(0, "rgba(255,226,150,0)"); m.addColorStop(0.5, `rgba(255,226,150,${0.09 + 0.03 * Math.sin(t / 3 + i)})`); m.addColorStop(1, "rgba(255,226,150,0)");
      g.fillStyle = m; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + w, -w * 0.5); g.lineTo(x + w + 100, H); g.lineTo(x + 100, H + w * 0.5); g.fill(); }
    g.globalCompositeOperation = "source-over";
  }
  const air = AIR[kind], f = air && fxOf(SKY[kind] = SKY[kind] || { name, x: 160, y: 90, ambient: true, once: false });
  if (f) {
    f.inst.update(dt); P.clearFrame(f.frame); f.inst.draw(f.frame, "front"); P.composite(f.frame, f.img.data, null); f.c2.putImageData(f.img, 0, 0);
    g.globalAlpha = /aurora|shooting|blizzard/.test(kind) ? 0.3 : 0.75; g.drawImage(f.can, 0, 0, f.can.width * air / f.can.height, air, 0, 0, W, H);
  }
  g.restore();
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
    : step === 2 ? `Hạ quái để mở lối ra phía đông` + count
    : step === 3 ? "Lối ra phía đông đã mở: đi tới cổng bên phải."
    : lines[step] || "";
  $("status").textContent = Object.keys(p.statuses).map((k) => STATUS_VI[k] || k).join(" · ");
  music(pk.map, w.map.kind === "boss" ? "boss" : "explore"); landSound((w.map.terrain || {}).feature || "stream"); listen(w);
  $("place").textContent = `Hồi ${pk.map} · Ải ${w.map.beat}/10 · ${pk.name}` + (w.map.kind === "boss" ? " · Trận trùm" : w.map.kind === "story" ? " · Làng" : " · Bãi săn");
  $("top").hidden = false;
  const n = w.scene === "play" && !dialog ? A.nearNpc(w) : null;
  $("hint").textContent = w.paused ? w.toast : n ? `E: ${n.name}` : w.scene === "dead" ? "Cai gục ngã. R: về trại (mất nửa số vàng mang theo)" : w.toast || "";
  if (w.toast && !w.toastAt) w.toastAt = w.time; if (w.toastAt && w.time - w.toastAt > 3) { w.toast = ""; w.toastAt = 0; }
  const b = w.map.boss;
  $("boss").hidden = !(w.map.gate.open && b.alive && Math.hypot(b.x - p.x, b.y - p.y) < 200);
  $("bosshp").style.width = Math.max(0, (100 * b.hp) / b.hpMax) + "%"; $("bossname").textContent = b.name + " · giai đoạn " + b.phase + "/" + b.phases;
}
// the camp's people as the studio painter drew them (painter19.py art people); false when a picture is missing
function painted_(n, map, cx, cy, flip) {
  if (!OBJ || n.id === "chest") return false;
  const ch = n.id === "lead" ? map.pack.map : 1, h = n.id === "lead" ? ({ 6: 20, 10: 21 }[ch] || 24) : 22;
  if (!IMG.obj || !OBJ.sprites[ch + "/npc_" + n.id]) return false;
  const x = n.x - cx, y = n.y - cy + 6;
  ctx.fillStyle = "rgba(0,0,0,.35)"; ctx.beginPath(); ctx.ellipse(x, y, h * 0.3, 1.8, 0, 0, 7); ctx.fill();
  const was = ctx.imageSmoothingEnabled; ctx.imageSmoothingEnabled = true; const ok = oDraw(ctx, ch, ["npc_" + n.id], x, y, h, flip); ctx.imageSmoothingEnabled = was; return ok;
}
function openDialog(npc) {
  forget();
  const r = A.interact(world, npc);
  if (r && r.kind === "talk") { dialog = { npc, lines: r.lines, i: 0 }; showLine(); }
  else if (r) { dialog = { npc, service: r.kind }; showService(npc); }
}
function showLine() { $("dlg").hidden = false; $("dlgname").textContent = dialog.npc.name; $("dlgtext").textContent = dialog.lines[dialog.i] || ""; $("dlgopts").textContent = dialog.i < dialog.lines.length - 1 ? "E: tiếp" : "E: đóng"; }
function nextLine() { if (!dialog) return; if (dialog.service) return closeDialog(); dialog.i++; if (dialog.i >= dialog.lines.length) closeDialog(); else showLine(); }
function closeDialog() { forget(); dialog = null; $("dlg").hidden = true; }
function showService(npc, refused) {
  const r = A.interact(world, npc), g = world.game;
  $("dlg").hidden = false; $("dlgname").textContent = npc.name;
  if (r.kind === "chest" && !dialog.a1) sfx("chest");
  if (r.kind === "chest") { $("dlgtext").textContent = `Rương giữ an toàn ${r.chest.gold} vàng và ${r.chest.potions} bình máu. Đồ trong rương không mất khi Cai gục ngã.`; $("dlgopts").textContent = "1: cất hết · 2: lấy hết · E: đóng"; dialog.a1 = "deposit"; dialog.a2 = "withdraw"; }
  if (r.kind === "market") { $("dlgtext").textContent = `Bình máu giá ${r.price} vàng. Cai có ${r.gold} vàng, ${r.potions} bình.`; $("dlgopts").textContent = "1: mua một bình · E: đóng"; dialog.a1 = "buy"; dialog.a2 = null; }
  if (r.kind === "smith") { $("dlgtext").textContent = g.weapon >= 10 ? "Vũ khí đã rèn tới bậc cao nhất." : `Rèn vũ khí lên +${r.weapon + 1}: ${r.cost} vàng. Sức đánh hiện tại ${r.attack}.`; $("dlgopts").textContent = g.weapon >= 10 ? "E: đóng" : "1: rèn · E: đóng"; dialog.a1 = g.weapon >= 10 ? null : "upgrade"; dialog.a2 = null; }
  if (refused && r.kind !== "chest") $("dlgtext").textContent += r.kind === "smith" ? ` Chưa đủ vàng: Cai có ${r.gold}.` : " Chưa đủ vàng.";
  if (refused && r.kind === "chest") $("dlgtext").textContent += " Không có gì để chuyển.";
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
  if (map.stage === A.STAGES * 10) {   // the last bell: the story ends here
    const g = world.game;
    $("legtitle").textContent = `Hạ ${pk.boss}. Hồi chuông thứ mười vang lên.`;
    $("legnext").textContent = `HẾT TRUYỆN. Cai về làng ở cấp ${g.level}, vũ khí +${g.weapon}, qua ${g.cleared.length}/100 map. Enter: về bản đồ, ải nào cũng chơi lại được.`;
    return;
  }
  $("legnext").textContent = next ? `Enter: lên đường tới ${next.name}` : `Đường tới ${pk.next || "Avalon"} đang được đội Studio 19 làm. Enter: về bản đồ.`;
}
function goNext() {
  $("legend").hidden = true; legendAt = 0; pressed.escape = false;
  const n = world.map.stage + 1;
  if (PACKS.find((x) => x.map === A.chapterOf(n))) start(n); else { menu(); menuAt = performance.now(); }   // the second half of a double click must not open a map
}
let menuAt = -1e9;
$("legend").addEventListener("click", () => { if (world && legendAt && performance.now() - legendAt > 700) goNext(); });
let sure = 0;   // starting over needs a second click within four seconds
$("again").addEventListener("click", () => {
  if (performance.now() - sure > 4000 || !sure) { sure = performance.now(); $("again").textContent = "Xoá hết tiến trình? Bấm lần nữa để chắc chắn"; setTimeout(() => { sure = 0; $("again").textContent = "Chơi lại từ đầu"; }, 4000); return; }
  sure = 0; $("again").textContent = "Chơi lại từ đầu"; for (const k of ["gold", "chest", "potions", "weapon", "level", "xp", "cleared", "unlocked"]) game[k] = A.newGame(PACKS)[k]; store(); menu();
});
function start(n) { closeDialog(); saveAt = 0; sceneWas = ""; $("legend").hidden = true; legendAt = 0; live.clear(); amb = null; world = A.startMap(game, n); $("menu").hidden = true; store(); }
function menu() {
  forget(); world = null; $("menu").hidden = false; for (const id of ["top", "boss", "legend", "dlg"]) $(id).hidden = true; $("hint").textContent = ""; const list = $("maps"); list.textContent = "";
  for (const pk of PACKS.slice().sort((a, b) => a.map - b.map)) {
    const row = document.createElement("div"), title = document.createElement("div");
    row.className = "chapter"; title.textContent = `Hồi ${pk.map}: ${pk.name}`; row.appendChild(title);
    const beats = document.createElement("div"); beats.className = "beats";
    for (let b = 1; b <= A.STAGES; b++) {
      const s = (pk.map - 1) * A.STAGES + b, open = s <= game.unlocked, btn = document.createElement("button");
      btn.textContent = (b === 1 ? "Làng" : b === A.STAGES ? "Trùm" : "Ải " + b) + (game.cleared.includes(s) ? " ✓" : "");
      btn.title = "Map " + s + "/100"; btn.disabled = !open; btn.onclick = () => { if (performance.now() - menuAt > 500) start(s); }; beats.appendChild(btn);
    }
    row.appendChild(beats); list.appendChild(row);
  }
  if (!PACKS.length) list.textContent = "Chưa có hồi nào qua nghiệm thu. Chạy Studio 19 (--story) để đội làm map.";
}
window.Avalon19View = { bgPic, backdrop, still, weather, start, menu, get world() { return world; }, game };
menu();
// Preview link for screenshots: Avalon-Cot-truyen.html#play=12&at=24&y=5 opens map 12 (chapter 2, stage 2) with Cai at tile column 24 (row 5; 13 if left out).
const q = /play=(\d+)(?:&at=(\d+))?(?:&y=(\d+))?/.exec(location.hash);
if (q && PACKS.some((pk) => pk.map === A.chapterOf(+q[1]))) { start(+q[1]); if (q[2]) { world.player.x = +q[2] * T; world.player.y = (q[3] ? +q[3] : 13) * T; } }
requestAnimationFrame(frame);
})();
