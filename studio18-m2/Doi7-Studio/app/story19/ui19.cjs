// The real page, played with real keys: a stage must lead to the next one, a boss to the next chapter, the last boss to the ending.
// node story19/ui19.cjs GAME.html   (Playwright, or edge19.cjs with the installed Edge; test19.cjs covers the rules, this covers the screens)
const path = require("path");
let chromium; try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("./edge19.cjs")); }   // without Playwright: the Edge that Windows has
if (process.env.DOI7_EDGE) ({ chromium } = require("./edge19.cjs"));
const file = require("url").pathToFileURL(path.resolve(process.argv[2])).href, LANES = 5;
let fails = 0; const ok = (c, m) => { if (!c) { fails++; console.log("FAIL " + m); } };
(async () => {
  const b = await chromium.launch();
  const open = async () => { const pg = await (await b.newContext({ viewport: { width: 960, height: 540 } })).newPage(); pg.on("pageerror", (e) => ok(false, "page error: " + e.message)); await pg.goto(file); return pg; };
  const until = (pg, f, arg) => pg.waitForFunction(f, arg, { timeout: 20000 }).then(() => true, () => false);
  const first = await open(), chapters = await first.evaluate(() => AVALON19_PACKS.map((p) => p.map).sort((x, y) => x - y));
  const stages = chapters.flatMap((c) => [(c - 1) * 10 + 1, (c - 1) * 10 + 5, c * 10]);
  const change = async (pg, s) => {
    await pg.evaluate((n) => { Avalon19View.start(n); const w = Avalon19View.world, m = w.map; w.player.inv = 1e9; m.mobs = [];
      if (m.kind === "boss") m.boss.hp = 0; else { m.gate.open = true; w.player.x = 38.2 * 16; w.player.y = 13.5 * 16; } }, s);
    await pg.keyboard.down("d");
    ok(await until(pg, () => !document.getElementById("legend").hidden), `map ${s}: the finished panel appears`);
    await pg.keyboard.up("d"); await pg.waitForTimeout(800); await pg.keyboard.press("Enter");
    const last = s % 10 === 0 && !chapters.includes(s / 10 + 1);
    ok(await until(pg, ([n, end]) => end ? !Avalon19View.world && !document.getElementById("menu").hidden : Avalon19View.world && Avalon19View.world.map.stage === n + 1, [s, last]), `map ${s}: Enter goes on to ${last ? "the map list" : "map " + (s + 1)}`);
    await pg.waitForTimeout(150); ok(await pg.evaluate(() => document.getElementById("legend").hidden), `map ${s}: the finished panel is gone from the next screen`);
  };
  const lane = async (pg, k) => { for (let i = k; i < stages.length; i += LANES) await change(pg, stages[i]); };
  await Promise.all([first, ...await Promise.all(Array.from({ length: LANES - 1 }, open))].map(lane));
  // on the page that has just come back from the map list: fall, rise, leave
  await first.evaluate((n) => { Avalon19View.start(n); Avalon19View.world.player.hp = 0; }, stages[0]);
  ok(await until(first, () => Avalon19View.world.scene === "dead"), "health at zero: Cai falls");
  await first.keyboard.press("r"); ok(await until(first, () => Avalon19View.world.scene === "play"), "R brings Cai back");
  await first.keyboard.press("Escape"); ok(await until(first, () => !Avalon19View.world), "Esc opens the map list");
  await first.evaluate((n) => Avalon19View.start(n), stages[0]);
  ok(await until(first, () => Avalon19View.world && Avalon19View.world.time > 0.3), "a stage runs again after the map list");
  // found by the play testers: each of these once went wrong
  const ev = (f, x) => first.evaluate(f, x), key = async (k) => { await first.keyboard.press(k); await first.waitForTimeout(90); }, txt = (id) => ev((i) => document.getElementById(i).textContent, id);
  const at = (id) => ev((i) => { const w = Avalon19View.world, n = w.map.npcs.find((o) => o.id === i); w.map.mobs = []; w.player.x = n.x + 4; w.player.y = n.y; }, id), gold = () => ev(() => Avalon19View.game.gold);
  const fresh = async () => { await ev((n) => Avalon19View.start(n), stages[0]); await first.waitForTimeout(150); };
  await fresh(); await key("r"); await ev(() => { Avalon19View.game.gold = 100; Avalon19View.world.player.hp = 0; }); await first.waitForTimeout(250);
  ok(await ev(() => Avalon19View.world.scene === "dead"), "an R tapped while alive does not skip the fall");
  await key("Escape"); ok(await gold() === 50, "leaving with Esc after a fall costs the same as R");
  ok(await ev(() => document.getElementById("top").hidden), "no status bar behind the map list");
  await key("Escape"); await key("p"); await fresh(); ok(await ev(() => Avalon19View.world && !Avalon19View.world.paused), "Esc and P tapped in the map list do nothing to the next map");
  await ev(() => { Avalon19View.game.gold = 200; }); await key("1"); await at("market"); await key("e"); ok(await gold() === 200, "a 1 tapped in the field buys nothing at the market");
  await key("1"); ok(await gold() === 185, "1 at the market buys one potion"); await ev(() => { Avalon19View.game.gold = 5; }); await key("1"); ok(/Chưa đủ vàng/.test(await txt("dlgtext")), "the market says when gold is short"); await key("e");
  await at("smith"); await key("e"); await key("1"); ok(/Chưa đủ vàng/.test(await txt("dlgtext")), "the smith says when gold is short"); await key("e");
  await key("p"); ok(/Tạm dừng/.test(await txt("hint")), "a pause beside a person says so"); await key("p");
  await ev(() => { Avalon19View.world.map.gate.open = true; }); await first.waitForTimeout(120); ok(/Lối ra/.test(await txt("quest")), "with the exit open the quest points to it, whoever was skipped");
  ok(!/Georgia/.test(await ev(() => getComputedStyle(document.getElementById("legtext")).fontFamily)), "story text uses a font with Vietnamese letters");
  await b.close(); console.log(fails ? fails + " screen check(s) failed" : `UI19 OK ${stages.length} stage changes`); process.exit(fails ? 1 : 0);
})();
