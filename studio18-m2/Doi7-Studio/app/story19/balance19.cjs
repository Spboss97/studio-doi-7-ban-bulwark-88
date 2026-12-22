// A player made of code walks the whole story with real blows, real health, bought potions and weapon upgrades.
// node story19/balance19.cjs PACK.json [...] [--runs 3] [--json out.json]
// It reports, per map, how long it took and how often Cai died, so the difficulty can be judged before a person plays.
const path = require("path"), fs = require("fs");
const A = require("./src19/core.js");
const args = process.argv.slice(2), opt = (n, d) => { const i = args.indexOf(n); return i < 0 ? d : args.splice(i, 2)[1]; };
const RUNS = +opt("--runs", 3), OUT = opt("--json", null);
const packs = args.map((f) => require(path.resolve(f)));
if (!packs.length) { console.log("no packs given"); process.exit(2); }
const WORLD = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "THE-GIOI.json"), "utf8")).maps.sort((a, b) => a.id - b.id);
const T = A.TILE, DT = 1 / 30, LIMIT = 600;   // seconds of play allowed on one map
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);

// steps to the target from every tile, so the player walks round rocks
function field(map, tx, ty) {
  const f = new Int16Array(A.W * A.H).fill(-1), q = [[tx, ty]];
  f[ty * A.W + tx] = 0;
  for (let i = 0; i < q.length; i++) {
    const [x, y] = q[i];
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const nx = x + dx, ny = y + dy, k = ny * A.W + nx;
      if (nx < 0 || ny < 0 || nx >= A.W || ny >= A.H || f[k] >= 0) continue;
      const gate = nx === map.gate.x && ny >= map.gate.y0 && ny <= map.gate.y1;
      if (gate ? !map.gate.open : map.solid[k] || (map.kind === "story" && x <= A.CAMP_W && nx <= A.CAMP_W && map.shut[k] && k !== ty * A.W + tx)) continue;
      f[k] = f[y * A.W + x] + 1; q.push([nx, ny]);
    }
  }
  return f;
}
const tile = (o) => [Math.max(0, Math.min(A.W - 1, Math.floor(o.x / T))), Math.max(0, Math.min(A.H - 1, Math.floor(o.y / T)))];
function step(p, f) {   // direction to the neighbouring tile that is nearest the target
  const [x, y] = tile(p); let best = null, low = f[y * A.W + x] < 0 ? 1e9 : f[y * A.W + x];
  for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const v = f[(y + dy) * A.W + x + dx];
    if (v >= 0 && v < low) { low = v; best = [(x + dx + 0.5) * T - p.x, (y + dy + 0.5) * T - p.y]; }
  }
  return best || [0, 0];
}
function shop(g) {   // the camp: weapon first when it is affordable with money left for potions
  while (g.weapon < 10 && g.gold >= 30 * g.weapon * g.weapon + 30) { g.gold -= 30 * g.weapon * g.weapon; g.weapon++; }
  while (g.potions < 6 && g.gold >= 15) { g.gold -= 15; g.potions++; }
}
function play(g, s) {
  const w = A.startMap(g, s), boss = w.map.kind === "boss";
  let t = 0, deaths = 0, lost = 0, drunk = 0, f = null, aim = null, think = 0, stuck = 0, last = { x: 0, y: 0 };
  while (t < LIMIT && w.scene !== "cleared" && w.scene !== "legend") {
    if (w.scene === "dead") { deaths++; if (deaths > 25) break; A.respawn(w); shop(g); f = null; continue; }
    const p = w.player, m = w.map; t += DT; think -= DT;
    if (think <= 0) {
      think = 0.3;
      const foes = m.mobs.filter((o) => o.alive && !o.flags.under);
      aim = null;
      if (!m.gate.open || boss) aim = foes.sort((a, b) => dist(a, p) - dist(b, p))[0] || null;
      if (boss && m.gate.open && m.boss.alive && (!aim || dist(aim, p) > 60)) aim = m.boss;
      if (!aim && !boss && m.gate.open) aim = { x: (A.W - 1) * T + 8, y: ((m.gate.y0 + m.gate.y1) / 2 + 0.5) * T, exit: true };
      if (aim) { const [ax, ay] = tile(aim); f = field(m, ax, ay); } else f = null;
      stuck = Math.hypot(p.x - last.x, p.y - last.y) < 2 && aim && dist(aim, p) > 24 ? stuck + 1 : 0; last = { x: p.x, y: p.y };
    }
    const inp = { x: 0, y: 0 };
    if (aim) {
      const d = dist(aim, p);
      let v = d < 30 && !aim.exit ? [aim.x - p.x, aim.y - p.y] : f ? step(p, f) : [0, 0];
      const guarded = aim.flags && (aim.flags.reflect || aim.flags.shell);
      if (!aim.exit && d < 26 && guarded) v = [p.x - aim.x, p.y - aim.y];
      if (!aim.exit && d < 30 && !guarded) inp.attack = true;
      if (stuck > 3) v = [Math.random() - 0.5, Math.random() - 0.5];
      [inp.x, inp.y] = v;
    }
    const danger = m.hazards.find((z) => !z.fired && dist(z, p) < z.r + 6);   // a warned circle: walk out of it
    if (danger) { inp.x = p.x - danger.x || 1; inp.y = p.y - danger.y; inp.dash = danger.arm - danger.t < 0.35; }
    const n = Math.hypot(inp.x, inp.y) || 1; inp.x /= n; inp.y /= n;
    if (p.statuses.confuse) { inp.x = -inp.x; inp.y = -inp.y; }
    if (p.hp < p.hpMax * 0.4) inp.potion = true;
    const hp = p.hp, pots = g.potions; A.tick(w, inp, DT); drunk += pots - g.potions; if (p.hp < hp) lost += (hp - p.hp) / p.hpMax;
  }
  return { s, kind: w.map.kind, ok: w.scene === "cleared" || w.scene === "legend", t: Math.round(t), deaths, lost: Math.round(lost * 100), drunk, level: g.level, weapon: g.weapon, gold: g.gold, potions: g.potions };
}
const all = [];
for (let r = 0; r < RUNS; r++) {
  let seed = 1234 + r * 77; Math.random = A.rng(seed);   // the same run every time
  const g = A.newGame(packs, null, WORLD);
  for (const pk of packs.slice().sort((a, b) => a.map - b.map)) for (let b = 1; b <= A.STAGES; b++) {
    const s = (pk.map - 1) * A.STAGES + b;
    shop(g);
    all.push({ run: r, ...play(g, s) });
  }
}
const stages = [...new Set(all.map((x) => x.s))];
let hard = 0;
console.log("map kind   time deaths lost% potions level weapon gold");
for (const s of stages) {
  const x = all.filter((a) => a.s === s), avg = (k) => x.reduce((n, a) => n + a[k], 0) / x.length, bad = x.some((a) => !a.ok) || avg("deaths") > 4;
  hard += bad;
  console.log(String(s).padStart(3), x[0].kind.padEnd(5), String(Math.round(avg("t"))).padStart(5), avg("deaths").toFixed(1).padStart(6), avg("lost").toFixed(0).padStart(5), avg("drunk").toFixed(1).padStart(7), avg("level").toFixed(0).padStart(5), avg("weapon").toFixed(0).padStart(6), avg("gold").toFixed(0).padStart(5), x.some((a) => !a.ok) ? "NOT FINISHED" : bad ? "TOO HARD" : "");
}
if (OUT) fs.writeFileSync(OUT, JSON.stringify(all));
console.log(`BALANCE19 ${hard ? hard + " map(s) to look at" : "OK"}, ${stages.length} maps, ${RUNS} runs`);
