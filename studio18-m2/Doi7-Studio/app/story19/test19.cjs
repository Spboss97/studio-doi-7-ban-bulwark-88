// Headless checks for the story runtime: node story19/test19.cjs PACK.json [PACK.json ...]
const A = require("./src19/core.js");
const packs = process.argv.slice(2).map((f) => require(require("path").resolve(f)));
let fails = 0;
const ok = (c, msg) => { if (!c) { fails++; console.log("FAIL " + msg); } };
if (!packs.length) { console.log("no packs given"); process.exit(2); }
for (const pack of packs) {
  const tag = "map " + pack.map;
  const g = A.newGame(packs);
  const w = A.startMap(g, pack.map);
  w.sure = true;
  const kinds = new Set(w.map.mobs.map((m) => m.id));
  ok(w.map.mobs.length === 60, tag + ": 60 monsters");
  ok(kinds.size === 10, tag + ": 10 monster kinds");
  ok(new Set(w.map.props.map((p) => p.kind)).size === (pack.props || []).length, tag + ": every prop kind placed");
  ok(["lead", "chest", "market", "smith"].every((id) => w.map.npcs.some((n) => n.id === id)), tag + ": camp has lead, chest, market, smith");
  ok(w.map.mobs.every((m) => m.hpMax >= pack.stats.hp && m.level >= pack.stats.level[0] && m.level <= pack.stats.level[1]), tag + ": stats follow the pack");
  ok(w.map.boss.hpMax === pack.stats.bossHP, tag + ": boss HP from the staff function");
  // every monster skill runs near Cai without breaking
  for (const kind of new Set(w.map.mobs.map((m) => m.mech[0]))) {
    const t = A.startMap(A.newGame(packs), pack.map); t.sure = true;
    const m = t.map.mobs.find((x) => x.mech[0] === kind);
    m.x = t.player.x + 20; m.y = t.player.y; m.home = { x: m.x, y: m.y }; t.map.mobs = [m]; m.cd = 0;
    try { for (let i = 0; i < 300; i++) A.tick(t, {}, 1 / 30); } catch (e) { ok(false, tag + ": skill " + kind + " threw " + e.message); }
    ok(t.player.hp < t.player.hpMax || ["heal_allies", "buff_allies", "front_shield", "shell", "reflect", "stealth", "revive", "split"].includes(kind) || t.game.gold < 20, tag + ": skill " + kind + " affects Cai");
  }
  // quest chain: talk, three services, 30 kills, boss, legend
  ok(A.questStep(w) === 0, tag + ": quest starts at q1");
  A.interact(w, w.map.npcs.find((n) => n.id === "lead"));
  ok(A.questStep(w) === 1, tag + ": q2 after talking to the lead");
  for (const id of ["chest", "market", "smith"]) A.interact(w, w.map.npcs.find((n) => n.id === id));
  ok(A.questStep(w) === 2, tag + ": q3 after the camp services");
  g.gold = 1000; const before = A.playerStats(g).attack;
  A.interact(w, w.map.npcs.find((n) => n.id === "smith"), "upgrade");
  ok(A.playerStats(g).attack > before, tag + ": smith upgrades the weapon");
  A.interact(w, w.map.npcs.find((n) => n.id === "market"), "buy");
  const pots = g.potions; A.interact(w, w.map.npcs.find((n) => n.id === "chest"), "deposit");
  ok(g.gold === 0 && g.chest.potions === pots, tag + ": chest stores gold and potions");
  for (const m of w.map.mobs.slice(0, 30)) { m.mech = ["dash"]; A.hitMob(w, m, 1e6, w.player); }
  ok(w.map.gate.open && A.questStep(w) === 3, tag + ": arena opens after 30 kills");
  w.player.x = w.map.boss.x - 15; w.player.y = w.map.boss.y; w.player.inv = 99;
  A.hitMob(w, w.map.boss, w.map.boss.hpMax * (1 - w.map.boss.second) + 1, w.player); A.tick(w, {}, 0.02);
  ok(w.map.boss.phase === 2, tag + ": boss enters phase two at its threshold");
  A.hitMob(w, w.map.boss, 1e9, w.player); A.tick(w, {}, 0.02);
  ok(w.scene === "legend" && g.unlocked === pack.map + 1 && A.questStep(w) === 4, tag + ": boss down opens the legend and the next chapter");
  // statuses
  const s = A.startMap(A.newGame(packs), pack.map), x0 = s.player.x;
  A.applyStatus(s.player, "root"); for (let i = 0; i < 10; i++) A.tick(s, { x: 1 }, 1 / 30);
  ok(s.player.x === x0, tag + ": root stops Cai");
  A.applyStatus(s.player, "burn"); const h0 = s.player.hp; for (let i = 0; i < 30; i++) A.tick(s, {}, 1 / 30);
  ok(s.player.hp < h0, tag + ": burn hurts over time");
}
// difficulty climbs map to map
const st = packs.map((p) => p.stats).sort((a, b) => a.level[0] - b.level[0]);
for (let i = 1; i < st.length; i++) ok(st[i].hp > st[i - 1].hp && st[i].damage > st[i - 1].damage && st[i].bossHP > st[i - 1].bossHP, "difficulty rises after map " + i);
console.log(fails ? fails + " checks failed" : "STORY19 OK " + packs.length + " pack(s)");
process.exit(fails ? 1 : 0);
