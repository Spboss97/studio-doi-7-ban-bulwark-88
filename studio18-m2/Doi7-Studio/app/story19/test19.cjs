// Headless checks for the story runtime (100 stages: 10 per chapter pack).
// node story19/test19.cjs PACK.json [PACK.json ...]
const path = require("path"), fs = require("fs");
const A = require("./src19/core.js");
const packs = process.argv.slice(2).map((f) => require(path.resolve(f)));
// two top-level functions of one name: the later silently replaces the earlier (this once muted the land sounds)
for (const file of require("fs").readdirSync(require("path").join(__dirname, "src19")).filter((n) => n.endsWith(".js"))) {
  const names = [...require("fs").readFileSync(require("path").join(__dirname, "src19", file), "utf8").matchAll(/^(?:async )?function ([\w$]+)/gm)].map((m) => m[1]);
  const twice = names.filter((n, i) => names.indexOf(n) !== i);
  if (twice.length) { console.error("DUPLICATE FUNCTION " + file + ": " + twice.join(", ")); process.exit(1); }
}
const worldFile = path.join(__dirname, "..", "THE-GIOI.json");
const WORLD = fs.existsSync(worldFile) ? JSON.parse(fs.readFileSync(worldFile, "utf8")).maps.sort((a, b) => a.id - b.id) : null;
let fails = 0;
const FILL = 32;   // obstacles in the field between the scenery frame (21 of 28 rows)
const ok = (c, msg) => { if (!c) { fails++; console.log("FAIL " + msg); } };
if (!packs.length) { console.log("no packs given"); process.exit(2); }
const game = () => A.newGame(packs, null, WORLD);
function crossable(map) {
  const T = A.TILE, seen = new Uint8Array(A.W * A.H), q = [[map.startX, 13]];
  seen[13 * A.W + map.startX] = 1;
  while (q.length) {
    const [x, y] = q.pop();
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= A.W || ny >= A.H || seen[ny * A.W + nx]) continue;
      const gate = nx === map.gate.x && ny >= map.gate.y0 && ny <= map.gate.y1;
      if (map.solid[ny * A.W + nx] && !gate) continue;
      seen[ny * A.W + nx] = 1; q.push([nx, ny]);
    }
  }
  if (map.kind === "boss") return !!seen[Math.floor(map.boss.y / T) * A.W + Math.floor(map.boss.x / T)];
  for (let y = map.gate.y0; y <= map.gate.y1; y++) if (seen[y * A.W + map.gate.x]) return true;
  return false;
}
for (const pack of packs) {
  const first = (pack.map - 1) * A.STAGES + 1, ob = A.obstacleKinds(pack);
  let lastHp = 0;
  for (let s = first; s < first + A.STAGES; s++) {
    const tag = "map " + s + " (chapter " + pack.map + ", stage " + A.beatOf(s) + ")";
    const g = game(), w = A.startMap(g, s);
    ok(w && w.map.stage === s && w.map.kind === A.stageKind(s), tag + ": builds as " + A.stageKind(s));
    const kinds = new Set(w.map.mobs.map((m) => m.kind));
    ok(crossable(w.map), tag + ": the road through the obstacles stays open");
    ok(w.map.props.length >= FILL, tag + ": rocks, walls and trees fill the field (" + w.map.props.length + ")");
    const groups = { rock: 0, wall: 0, tree: 0 };
    for (const p of w.map.props) for (const k of Object.keys(groups)) if (ob[k].includes(p.kind)) groups[k]++;
    ok(groups.rock && groups.wall && groups.tree, tag + ": has boulders, walls and trees " + JSON.stringify(groups));
    if (w.map.kind === "hunt") {
      ok(kinds.size >= 3 && kinds.size <= 4, tag + ": 3-4 monster kinds (" + kinds.size + ")");
      ok(w.map.npcs.length === 0 && !w.map.boss.alive, tag + ": no camp and no boss on a hunting ground");
      const hp = Math.max(...w.map.mobs.map((m) => m.hpMax));
      ok(hp >= lastHp, tag + ": difficulty does not drop (" + hp + " vs " + lastHp + ")"); lastHp = hp;
    }
    if (WORLD) ok(w.map.mobs.every((m) => m.hpMax >= Math.round(WORLD[s - 1].hp)), tag + ": monster HP follows Avalon-17 map " + s);
    if (w.map.kind === "story") {
      ok(["lead", "chest", "market", "smith"].every((id) => w.map.npcs.some((n) => n.id === id)), tag + ": village has lead, chest, market, smith");
      ok(A.questStep(w) === 0, tag + ": quest starts at q1");
      const boss_ = w.map.npcs.find((n) => n.id === "lead"), up = w.player.y - boss_.y;
      { const all = [...w.map.npcs, { ...w.player, id: "Cai" }], near = []; for (let i = 0; i < all.length; i++) for (let j = 0; j < i; j++) if (Math.hypot(all[i].x - all[j].x, all[i].y - all[j].y) < 26) near.push(all[i].id + "/" + all[j].id);
        ok(!near.length, tag + ": people in the camp stand apart, E reaches the one meant (" + near + ")");
        ok(all.every((n) => n.x > A.TILE && n.x < (A.CAMP_W + 1) * A.TILE && n.y > 5 * A.TILE && n.y < (A.H - 5) * A.TILE && !w.map.solid[Math.floor(n.y / A.TILE) * A.W + Math.floor(n.x / A.TILE)]), tag + ": everyone stands on open camp ground"); }
      ok(up < 4.5 * A.TILE, tag + ": the first person to talk to is not hidden behind the top bar (" + Math.round(up / A.TILE) + " tiles up)");
      { const c = A.startMap(game(), w.map.stage); c.player.x = 8.5 * A.TILE; const hp = c.player.hp; c.map.mobs.forEach((m, i) => { m.x = (A.CAMP_W + 2) * A.TILE; m.y = c.player.y + (i % 5 - 2) * 8; });
        for (let i = 0; i < 300; i++) A.tick(c, { x: 0, y: 0 }, 1 / 30);
        ok(c.player.hp >= hp && c.map.mobs.every((m) => m.x >= (A.CAMP_W + 1) * A.TILE), tag + ": the camp is safe"); }
      A.interact(w, w.map.npcs.find((n) => n.id === "lead"));
      ok(A.questStep(w) === 1, tag + ": q2 after talking to the lead");
      for (const id of ["chest", "market", "smith"]) A.interact(w, w.map.npcs.find((n) => n.id === id));
      ok(A.questStep(w) === 2, tag + ": hunt after the camp services");
    }
    if (w.map.kind !== "boss") {
      for (const m of w.map.mobs.slice(0, w.map.target)) for (let hit = 0; hit < 3 && m.alive; hit++) A.hitMob(w, m, 1e6, w.player);   // revive monsters get up once
      ok(w.map.gate.open, tag + ": exit opens after " + w.map.target + " kills");
      w.map.mobs = []; w.player.inv = 99; w.player.x = (A.W - 2.5) * A.TILE; { const mid = (w.map.gate.y0 + w.map.gate.y1) / 2, dry = [mid, 13, 14, 12, 15].find((y) => !A.hits(w.map, w.player.x, (y + 0.5) * A.TILE, 5)); w.player.y = ((dry === undefined ? mid : dry) + 0.5) * A.TILE; }   // on the dry part of the way out
      for (let i = 0; i < 60 && w.scene === "play"; i++) A.tick(w, { x: 1 }, 1 / 30);
      ok(w.scene === "cleared" && g.unlocked === s + 1, tag + ": walking out clears the stage and opens the next (" + w.scene + ", " + g.unlocked + ")");
    } else {
      ok(kinds.size <= 2 && w.map.boss.alive && w.map.boss.hpMax === A.bossHP(pack) && A.bossHP(pack) > (pack.stats.bossHP || 280), tag + ": boss map with the staff's boss HP plus stamina");
      w.map.mobs = []; w.player.x = w.map.boss.x - 15; w.player.y = w.map.boss.y; w.player.inv = 99;
      A.hitMob(w, w.map.boss, w.map.boss.hpMax * (1 - w.map.boss.second) + 1, w.player); A.tick(w, {}, 0.02);
      ok(w.map.boss.phase === 2, tag + ": boss enters phase two at its threshold");
      A.hitMob(w, w.map.boss, 1e9, w.player); A.tick(w, {}, 0.02);
      ok(w.scene === "legend" && g.unlocked === s + 1, tag + ": boss down opens the legend and the next chapter");
    }
  }
  const tag = "chapter " + pack.map;
  for (let k = 0; k < (pack.monsters || []).length; k++) {
    const t = A.startMap(game(), first + 1); t.sure = true;
    const m = A.spawnMob(pack, pack.monsters[k], k, { x: t.player.x + 20, y: t.player.y }, A.rng(k + 1));
    t.map.mobs = [m]; m.cd = 0;
    try { for (let i = 0; i < 300; i++) A.tick(t, {}, 1 / 30); } catch (e) { ok(false, tag + ": skill " + m.mech[0] + " threw " + e.stack); }
  }
}
// a boss borrows the skills of its chapter's monsters: with any of them it must stay beatable, and what it calls must be killable
for (const mech of A.MECH) {
  const w = A.startMap(game(), packs[0].map * A.STAGES), b = w.map.boss, tag = "boss with " + mech;
  b.mechs = [[mech]]; b.second = 0; b.phases = 1; w.map.mobs.forEach((m) => { m.x = m.y = 0; m.home = { x: 0, y: 0 }; m.speed = 0; m.mech = []; });
  b.hp = b.hpMax = 3000;
  try {
    for (let t = 0; t < 150 && b.alive; t += 1 / 30) {
      w.player.inv = 1; w.player.hp = w.player.hpMax; w.player.statuses = {}; w.player.x = b.x - 15; w.player.y = b.y; w.player.face = { x: 1, y: 0 };
      A.tick(w, { attack: true }, 1 / 30); if (w.scene === "dead") A.respawn(w);
    }
    ok(!b.alive, tag + ": can be beaten (" + Math.round(b.hp) + " HP left)");
    for (const m of w.map.mobs.filter((x) => x.minion)) { A.hitMob(w, m, 1e6, w.player); ok(!m.alive && !m.boss, tag + ": what it calls can be killed"); }
  } catch (e) { ok(false, tag + ": threw " + e.stack); }
}
// the road reaches the exit whatever the random seed (the fixed seeds of 100 maps once hid a 2% chance of a walled-off exit)
if (WORLD) {
  let blocked = 0, tried = 0;
  for (let i = 1; i <= 24; i++) for (const lay of A.LAYOUTS) {
    const pack = packs[i % packs.length], b = 2 + (i % 8), lp = { ...pack, layout: { ["s" + b]: lay }, density: { ["s" + b]: "dense" } };
    const g = A.newGame(packs.map((p) => (p === pack ? lp : p)), null, WORLD.map((m) => ({ ...m, seed: m.seed + i * 7919 })));
    tried++; if (!crossable(A.startMap(g, (pack.map - 1) * A.STAGES + b).map)) blocked++;
  }
  ok(!blocked, "random seeds: road stays open (" + blocked + " of " + tried + " walled off)");
}
// every layout the staff can pick (rot.js cellular, digger, noise) keeps the road open and the monsters reachable
for (const lay of A.LAYOUTS) for (const dens of ["sparse", "normal", "dense"]) for (const pack of packs) {
  const lp = { ...pack, layout: {}, density: {} };
  for (let b = 2; b <= 9; b++) { lp.layout["s" + b] = lay; lp.density["s" + b] = dens; }
  const g = A.newGame(packs.map((p) => (p === pack ? lp : p)), null, WORLD);
  for (let b = 2; b <= 9; b++) {
    const s = (pack.map - 1) * A.STAGES + b, w = A.startMap(g, s), tag = "layout " + lay + "/" + dens + " map " + s;
    ok(w.map.layout === lay, tag + ": uses the staff's layout");
    ok(crossable(w.map), tag + ": road stays open");
    const filled = w.map.props.length + Array.from(w.map.feat).filter((v) => v === 1).length;
    ok(filled >= FILL, tag + ": field is filled with obstacles and terrain (" + filled + ")");
    ok(w.map.mobs.every((m) => !w.map.solid[Math.floor(m.y / A.TILE) * A.W + Math.floor(m.x / A.TILE)]), tag + ": no monster inside a rock");
  }
}
// all 100 maps: chapter terrain follows the story, deeper stages are wilder, no two maps alike
{
  const script = JSON.parse(fs.readFileSync(path.join(__dirname, "script_en.json"), "utf8")).maps;
  const ten = script.map((c) => ({ ...packs[(c.id - 1) % packs.length], map: c.id, name: c.name, scenery: c.scenery, props: c.props || packs[0].props, terrain: undefined, boss: c.boss, en: undefined, monsters: (c.monsters || []).map((x, k) => ({ ...(packs[0].monsters[k] || {}), id: "m" + c.id + "-" + k, name: x[0], skill: x[1] })) }));
  const want = { 1: "cracks", 2: "stream", 3: "swamp", 4: "rails", 5: "graves", 6: "river", 7: "ramparts", 8: "ice", 9: "lava", 10: "lake" };
  const g = A.newGame(ten, null, WORLD), seen = new Map(), count = {}, met = {}, marks = {};
  for (let s = 1; s <= 100; s++) {
    const w = A.startMap(g, s), m = w.map, ch = A.chapterOf(s), tag = "map " + s;
    ok(m.terrain.feature === want[ch], tag + ": chapter " + ch + " terrain is " + want[ch] + " (" + m.terrain.feature + ")");
    ok(crossable(m), tag + ": bridges keep the road across the " + m.terrain.feature);
    const sig = A.hash(Array.from(m.solid).join("") + Array.from(m.feat).join("") + m.layout + m.terrain.ground);
    ok(!seen.has(sig), tag + ": unlike every other map" + (seen.has(sig) ? " (same as map " + seen.get(sig) + ")" : "")); seen.set(sig, s);
    const n = m.mobs.filter((x) => !x.minion).length, b = A.beatOf(s);
    ok(n >= 10 && n <= 20, tag + ": 10-20 monsters (" + n + ")");
    if (m.kind === "hunt") { ok(b === 2 || n > count[s - 1], tag + ": more monsters than the stage before (" + n + ")"); if (b === 2 && ch > 1) ok(n >= count[s - 10], tag + ": no fewer than chapter " + (ch - 1)); }
    count[s] = n;
    for (const x of m.mobs) (met[ch] = met[ch] || new Set()).add(x.name);
    if (m.kind === "boss") {
      ok((m.corners || []).length === 4 && m.corners.every((c) => A.LANDMARKS.includes(c.kind)), tag + ": four boss landmarks in the corners");
      ok(m.corners.every((c) => m.solid[c.y * A.W + c.x]), tag + ": landmarks stand as obstacles");
      marks[ch] = m.corners.map((c) => c.kind);
    } else ok(!(m.corners || []).length, tag + ": landmarks only on boss maps");
  }
  for (const [ch, k] of [[1, "ruined_house"], [2, "great_tree"], [3, "dead_tree"], [5, "grave_cross"], [6, "shipwreck"], [8, "crystal_spire"], [9, "lava_vent"]]) ok(marks[ch] && marks[ch].includes(k), "chapter " + ch + " boss map has a " + k + " (" + marks[ch] + ")");
  for (const [ch, who] of [[4, ["Cave Bat", "Crystal Spider"]], [3, ["Giant Leech", "Poison Frog"]], [9, ["Lava Lizard", "Ember Spider"]]]) for (const name of who) ok(met[ch] && met[ch].has(name), "chapter " + ch + " grounds hold the " + name);
  const habit = (name) => A.habitatOf({ name, skill: "" });
  ok(habit("Cave Bat").includes("cave") && habit("Crystal Spider").includes("cave") && habit("Lava Lizard").includes("fire"), "monsters know where they live");
  for (const ch of [6, 9]) {
    const wet = (s) => Array.from(A.startMap(g, s).map.feat).filter((v) => v === 1).length;
    ok(wet(ch * 10 - 1) > wet((ch - 1) * 10 + 2), "chapter " + ch + ": the " + want[ch] + " grows deeper into the chapter");
  }
}
// the shipped page shows Vietnamese names; the engine still reads the English originals (pack.en)
{
  const vi = { ...packs[0], map: 9, name: "Núi Lửa Ngủ Say", scenery: "", props: [], terrain: undefined, en: { name: "Sleeping Volcano", boss: "the Awakened Fire Dragon", monsters: [] } };
  ok(A.terrainOf(vi).feature === "lava", "Vietnamese chapter name: terrain still read from the English original");
}
if (!A.ROT_READY) ok(false, "rot.js not found in story19/vendor/rot");
// nobody walks through anything: Cai strolls and dashes at random over every map, his feet never on a closed tile or a painted thing
let LIQ = 0;
{ let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let s = 1; s <= 100; s++) if (packs.some((q) => q.map === Math.ceil(s / 10))) {
    const w = A.startMap(game(), s), m = w.map, p = w.player, room = m.room; let bad = 0, far = 0, mv = { x: 1, y: 0 }; m.boss.alive = false;
    const spawn = m.mobs.filter((q) => m.shut[Math.floor(q.y / A.TILE) * A.W + Math.floor(q.x / A.TILE)]).length; m.mobs = [];
    ok(!spawn, `map ${s}: no monster starts inside the scenery (${spawn})`); ok(!A.hits(m, p.x, p.y, 5), `map ${s}: Cai starts on free ground`);
    ok(m.props.every((q) => !m.shut[q.y * A.W + q.x]), `map ${s}: obstacles stand on open ground`);
    for (const n of m.npcs) ok(!A.blocked(m, n.x, n.y + A.FEET - 0.5), `map ${s}: ${n.id} stands on free ground`);
    for (let i = 0; i < 1500; i++) { if (i % 25 === 0) mv = { x: Math.round(rnd() * 2 - 1), y: Math.round(rnd() * 2 - 1) }; p.inv = 9; A.tick(w, { ...mv, dash: rnd() < 0.05 }, 1 / 30); far = Math.max(far, Math.abs(p.x - 100));
      const x = p.x / A.TILE, y = (p.y + A.FEET) / A.TILE, k = Math.floor(y) * A.W + Math.floor(x); const on = m.bridge && m.bridge[Math.floor((p.y + A.FEET) / 2) * A.W * A.TILE / 2 + Math.floor(p.x / 2)]; if (on) continue; if (A.hits(m, p.x, p.y, 5) || (m.solid[k] && !m.soft[k]) || (m.kind === "story" && m.walls.some(([a, b, c, d]) => x > a && x < c && y > b && y < d && x < A.CAMP_W + 1))) bad++; }
    if (m.bridge) ok(!m.props.some((q) => { for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) if (m.bridge[(q.y * 8 + j) * A.W * 8 + q.x * 8 + i]) return true; return false; }), `map ${s}: no obstacle stands on a bridge`);
    if (m.wet && m.gate.x > 0) { const o = [13.5, 14.5].every((y) => { for (let x = A.W - 2; x <= A.W - 0.6; x += 0.1) { const k = Math.floor((y * A.TILE + A.FEET) / 2) * A.W * A.TILE / 2 + Math.floor(x * A.TILE / 2); if (y < 14 && m.wet[k]) return false; } return true; }); ok(o, `map ${s}: the middle of the way out is dry`); }
    if (m.wet) {   // on a map with liquid: the soles are never in it unless a bridge is under them, and every real bridge is walked onto from the land
      const CW = A.W * A.TILE / 2, cell = (x, y) => Math.floor(y / 2) * CW + Math.floor(x / 2); let swim = 0; p.x = A.startMap(game(), s).player.x; p.y = A.startMap(game(), s).player.y;
      for (let i = 0; i < 3000; i++) { if (i % 30 === 0) mv = { x: Math.round(rnd() * 2 - 1), y: Math.round(rnd() * 2 - 1) }; p.inv = 9; A.tick(w, { ...mv, dash: rnd() < 0.05 }, 1 / 30); for (const a of [-5, 0, 5]) { const k = cell(p.x + a, p.y + A.FEET); if (m.wet[k] && !(m.bridge && m.bridge[k])) { swim++; break; } } }
      ok(!swim, `map ${s}: Cai never walks in water (${swim} of 3000 steps)`); LIQ++;
    }
    ok(!bad, `map ${s}: Cai never stands in an obstacle (${bad} of 1500 steps)`);
    // every person in a camp and the exit can be reached on foot, checked every 4 pixels with the body's full width
    const N = 4, C = A.W * A.TILE / N, R = A.H * A.TILE / N, seen = new Uint8Array(C * R), w2 = A.startMap(game(), s), q = [Math.round(w2.player.x / N) + Math.round(w2.player.y / N) * C]; seen[q[0]] = 1; w2.map.gate.open = true;
    while (q.length) { const i = q.pop(); for (const j of [i + 1, i - 1, i + C, i - C]) if (j > 0 && j < C * R && !seen[j] && !A.hits(w2.map, (j % C) * N, Math.floor(j / C) * N, 5)) { seen[j] = 1; q.push(j); } }
    const got = (x, y, r) => { for (let b = -r; b <= r; b += N) for (let a = -r; a <= r; a += N) if (a * a + b * b < r * r && seen[Math.round((x + a) / N) + Math.round((y + b) / N) * C]) return true; return false; };
    for (const n of m.npcs) ok(got(n.x, n.y, 22), `map ${s}: Cai can walk up to ${n.id}`);
    if (m.kind === "boss") ok(got(m.boss.x, m.boss.y, 20), `map ${s}: the boss can be reached`); else ok(got((A.W - 1.5) * A.TILE, 14 * A.TILE, 20), `map ${s}: the exit can be reached`);
    ok(A.startMap(game(), s).map.mobs.every((n) => got(n.x, n.y, 24)), `map ${s}: every monster can be reached`);
  } }
// found by the play testers
{ const quiet = (s) => { const w = A.startMap(game(), s); w.map.mobs = []; w.map.gate.open = w.map.kind === "boss"; w.map.boss.cd = 1e9; return w; }, still = { x: 0, y: 0 };
  const last = packs[0].map * 10;
  { const w = quiet(last), b = w.map.boss; b.hp = 0; w.player.hp = 1; b.x = w.player.x + 4; b.y = w.player.y; b.hit = 0; A.tick(w, still, 1 / 60); ok(w.player.dead && w.scene === "legend", "both fall at once: the victory stands"); }
  for (const pk of packs) { const w = quiet(pk.map * 10), m = w.map, b = m.boss, free = new Set(m.props.map((q) => q.y * A.W + q.x)); let ghost = 0;
    for (let y = A.FRAME_TOP; y < A.H - A.FRAME_BOTTOM; y++) for (let x = 1; x < A.W - 1; x++) { const j = y * A.W + x; if (m.solid[j] && !m.shut[j] && !m.feat[j] && !free.has(j) && !m.corners.some((c) => Math.abs(c.x - x) < 2 && Math.abs(c.y - y) < 2)) ghost++; }
    ok(ghost === 0, `map ${pk.map * 10}: no invisible walls (${ghost})`);
    w.player.inv = 1e9; let near = 1e9; for (let t = 0; t < 40 * 30 && near > 24; t++) { A.tick(w, still, 1 / 30); near = Math.hypot(b.x - w.player.x, b.y - w.player.y); } ok(near <= 24, `map ${pk.map * 10}: the boss finds the way to Cai`); }
  const run = (x, y, n, dt, set) => { const w = quiet(last); w.map.boss.alive = false; w.map.solid.fill(0); Object.assign(w.player, { x: 320, y: 220 }, set); for (let i = 0; i < n; i++) A.tick(w, { x, y, dash: i === 0 }, dt); return Math.hypot(w.player.x - 320, w.player.y - 220); };
  ok(Math.abs(run(1, 0, 10, 1 / 60) - run(1, 1, 10, 1 / 60)) < 1, "a dash is as long slantwise as straight");
  const push = (hz) => run(0, 0, hz, 1 / hz, { kx: 160, ky: 0, dashCd: 9 }); ok(Math.abs(push(30) - push(240)) < 1, "a push is as far on every screen");
  { const w = quiet(last), b = w.map.boss; b.hp = 1e6; w.player.x = b.x - 14; w.player.y = b.y; w.player.face = { x: 1, y: 0 }; w.player.inv = 1e9; w.player.statuses.root = 5; const hp = b.hp; for (let i = 0; i < 8; i++) A.tick(w, { x: 0, y: 0, attack: true }, 1 / 60); ok(b.hp < hp, "tied feet do not stop the sword"); }
}
const old = A.newGame(packs, { cleared: [1], unlocked: 2 });
ok(old.unlocked === 11 && old.cleared.length === 10, "old save: chapter 1 cleared becomes stages 1-10");
console.log(fails ? fails + " checks failed" : "STORY19 OK " + packs.length + " chapter(s), " + packs.length * A.STAGES + " maps, " + LIQ + " with liquid");
process.exit(fails ? 1 : 0);
