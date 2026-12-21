// Headless checks for the story runtime (100 stages: 10 per chapter pack).
// node story19/test19.cjs PACK.json [PACK.json ...]
const path = require("path"), fs = require("fs");
const A = require("./src19/core.js");
const packs = process.argv.slice(2).map((f) => require(path.resolve(f)));
const worldFile = path.join(__dirname, "..", "THE-GIOI.json");
const WORLD = fs.existsSync(worldFile) ? JSON.parse(fs.readFileSync(worldFile, "utf8")).maps.sort((a, b) => a.id - b.id) : null;
let fails = 0;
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
    ok(w.map.props.length >= 40, tag + ": rocks, walls and trees fill the field (" + w.map.props.length + ")");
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
      A.interact(w, w.map.npcs.find((n) => n.id === "lead"));
      ok(A.questStep(w) === 1, tag + ": q2 after talking to the lead");
      for (const id of ["chest", "market", "smith"]) A.interact(w, w.map.npcs.find((n) => n.id === id));
      ok(A.questStep(w) === 2, tag + ": hunt after the camp services");
    }
    if (w.map.kind !== "boss") {
      for (const m of w.map.mobs.slice(0, w.map.target)) A.hitMob(w, m, 1e6, w.player);
      ok(w.map.gate.open, tag + ": exit opens after " + w.map.target + " kills");
      w.map.mobs = []; w.player.inv = 99; w.player.x = (A.W - 2.5) * A.TILE; w.player.y = ((w.map.gate.y0 + w.map.gate.y1) / 2 + 0.5) * A.TILE;
      for (let i = 0; i < 60 && w.scene === "play"; i++) A.tick(w, { x: 1 }, 1 / 30);
      ok(w.scene === "cleared" && g.unlocked === s + 1, tag + ": walking out clears the stage and opens the next (" + w.scene + ", " + g.unlocked + ")");
    } else {
      ok(kinds.size <= 2 && w.map.boss.alive && w.map.boss.hpMax === (pack.stats.bossHP || 280), tag + ": boss map with the staff's boss HP");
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
// every layout the staff can pick (rot.js cellular, digger, noise) keeps the road open and the monsters reachable
for (const lay of A.LAYOUTS) for (const dens of ["sparse", "normal", "dense"]) for (const pack of packs) {
  const lp = { ...pack, layout: {}, density: {} };
  for (let b = 2; b <= 9; b++) { lp.layout["s" + b] = lay; lp.density["s" + b] = dens; }
  const g = A.newGame(packs.map((p) => (p === pack ? lp : p)), null, WORLD);
  for (let b = 2; b <= 9; b++) {
    const s = (pack.map - 1) * A.STAGES + b, w = A.startMap(g, s), tag = "layout " + lay + "/" + dens + " map " + s;
    ok(w.map.layout === lay, tag + ": uses the staff's layout");
    ok(crossable(w.map), tag + ": road stays open");
    ok(w.map.props.length >= 40, tag + ": field is filled (" + w.map.props.length + ")");
    ok(w.map.mobs.every((m) => !w.map.solid[Math.floor(m.y / A.TILE) * A.W + Math.floor(m.x / A.TILE)]), tag + ": no monster inside a rock");
  }
}
if (!A.ROT_READY) ok(false, "rot.js not found in story19/vendor/rot");
const old = A.newGame(packs, { cleared: [1], unlocked: 2 });
ok(old.unlocked === 11 && old.cleared.length === 10, "old save: chapter 1 cleared becomes stages 1-10");
console.log(fails ? fails + " checks failed" : "STORY19 OK " + packs.length + " chapter(s), " + packs.length * A.STAGES + " maps");
process.exit(fails ? 1 : 0);
