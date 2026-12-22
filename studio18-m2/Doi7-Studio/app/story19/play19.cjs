// Hands and eyes for a play tester: the real page, real keys, screenshots, and what the game says about itself.
// node story19/play19.cjs GAME.html TEST.cjs OUTDIR     TEST.cjs: module.exports = async (g) => { ... }
//   g.start(n)            open map n (cheat: skips the lock)      g.menu()  g.reload()  g.click(css)
//   g.press(k, times)     tap a key      g.hold(k, ms)   hold it   g.wait(ms)     g.set({hp, gold, potions, level, weapon, unlocked})
//   g.go(x, y, secs)      walk there on foot round the walls (map tiles), true when he arrives
//   g.talk(id)            walk to lead, chest, market, smith, folk0-folk2 and press E
//                         each E shows the next line and the last E closes; one more E near him opens it again. Escape closes.
//   g.fight(secs)         hunt with real keys until the exit opens, the boss falls, Cai falls or time is up
//   g.exit(secs)          walk out through the open gate            g.shot(name)   screenshot into OUTDIR
//   g.state()             scene, map, health, gold, quest text, dialogue, mobs, boss, gate, page text
//   g.js(fn, arg)         run fn(arg) in the page (Avalon19View.world, .game)        g.note(text)  g.bug(text)
const fs = require("fs"), path = require("path"), { chromium } = require("./edge19.cjs");
const [file, test, out] = process.argv.slice(2).map((p) => path.resolve(p));
const MAX = +(process.env.DOI7_PLAY_MAX || 100) * 1000, wait = (ms) => new Promise((r) => setTimeout(r, ms));
// in the page: one look at the world and which way to walk to reach (tx, ty)
function look(to) {
  const w = Avalon19View.world; if (!w) return { scene: "menu" };
  const m = w.map, p = w.player, W = 40, H = Math.round(m.solid.length / W), T = 16, near = (o) => Math.hypot(o.x - p.x, o.y - p.y);
  const foes = m.mobs.filter((o) => o.alive && !o.flags.under).sort((a, b) => near(a) - near(b));
  let aim = to; if (to === "foe") aim = foes[0] || (m.boss.alive ? m.boss : null);
  const r = { scene: w.scene, x: p.x / T, y: p.y / T, hp: p.hp / p.hpMax, open: m.gate.open, boss: m.boss.alive, kind: m.kind, foes: foes.length, W, H };
  if (!aim) return r;
  const tile = (o) => [Math.max(0, Math.min(W - 1, Math.floor(o.x / T))), Math.max(0, Math.min(H - 1, Math.floor(o.y / T)))], [ax, ay] = tile(aim), [px, py] = tile(p);
  const f = new Int16Array(W * H).fill(-1), q = [[ax, ay]]; f[ay * W + ax] = 0;
  for (let i = 0; i < q.length; i++) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = q[i][0] + dx, y = q[i][1] + dy, k = y * W + x; if (x < 0 || y < 0 || x >= W || y >= H || f[k] >= 0) continue;
    if (x === m.gate.x && y >= m.gate.y0 && y <= m.gate.y1 ? !m.gate.open : m.solid[k]) continue; f[k] = f[q[i][1] * W + q[i][0]] + 1; q.push([x, y]); }
  const here = f[py * W + px]; let v = [aim.x - p.x, aim.y - p.y];
  if (near(aim) > 24) { let low = here < 0 ? 1e9 : here; v = [0, 0]; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const h = f[(py + dy) * W + px + dx]; if (h >= 0 && h < low) { low = h; v = [(px + dx + 0.5) * T - p.x, (py + dy + 0.5) * T - p.y]; } } }
  const z = m.hazards.find((h) => !h.fired && near(h) < h.r + 6); if (z && to === "foe") v = [p.x - z.x || 1, p.y - z.y];
  const guarded = aim.flags && (aim.flags.reflect || aim.flags.shell);
  return { ...r, v, d: near(aim), steps: here, guarded: !!guarded };
}
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(), pg = await (await b.newContext({ viewport: { width: 1280, height: 720 }, front: true })).newPage(), log = [], down = new Set(), t0 = Date.now();
  const say = (kind, text) => { const line = `[${((Date.now() - t0) / 1000).toFixed(1)}s] ${kind} ${typeof text === "string" ? text : JSON.stringify(text)}`; log.push(line); console.log(line); };
  pg.on("pageerror", (e) => say("PAGE ERROR", e.message.slice(0, 400)));
  const url = require("url").pathToFileURL(file).href, loaded = async () => { await pg.goto(url); await pg.waitForFunction(() => !!window.Avalon19View, null, { timeout: 30000 }); await wait(1500); };
  const only = async (want) => { for (const k of [...down]) if (!want.includes(k)) { down.delete(k); await pg.keyboard.up(k); } for (const k of want) if (!down.has(k)) { down.add(k); await pg.keyboard.down(k); } };
  const keysFor = (v) => { const k = []; if (v[0] > 2) k.push("d"); if (v[0] < -2) k.push("a"); if (v[1] > 2) k.push("s"); if (v[1] < -2) k.push("w"); return k; };
  const clear = async () => { if (await pg.evaluate(() => !document.getElementById("dlg").hidden)) { say("NOTE", "a dialogue was still open: closed with Escape"); await pg.keyboard.press("Escape"); await wait(120); } };
  const g = { wait, note: (t) => say("NOTE", t), bug: (t) => say("BUG", t), js: (f, a) => pg.evaluate(f, a), reload: loaded,
    start: async (n) => { await only([]); await pg.evaluate((s) => Avalon19View.start(s), n); await wait(400); }, menu: async () => { await only([]); await pg.evaluate(() => Avalon19View.menu()); await wait(200); },
    press: async (k, times = 1) => { for (let i = 0; i < times; i++) { await pg.keyboard.press(k); await wait(90); } }, hold: async (k, ms) => { await pg.keyboard.down(k); await wait(ms); await pg.keyboard.up(k); await wait(60); },
    click: async (css) => { const r = await pg.evaluate((c) => { const e = document.querySelector(c); if (!e) return null; e.scrollIntoView({ block: "center" }); const q = e.getBoundingClientRect(); return [q.x + q.width / 2, q.y + q.height / 2]; }, css); if (!r) return false; await pg.mouse.click(...r); await wait(200); return true; },
    set: (o) => pg.evaluate((v) => { const w = Avalon19View.world, q = Avalon19View.game; for (const k in v) if (k === "hp") { if (w) w.player.hp = v[k]; } else q[k] = v[k]; }, o),
    shot: async (name) => { await pg.screenshot({ path: path.join(out, name + ".png") }); say("SHOT", path.join(out, name + ".png")); },
    go: async (x, y, secs = 15) => { await clear(); const end = Date.now() + secs * 1000, to = { x: (x + 0.5) * 16, y: (y + 0.5) * 16 }; let s; do { s = await pg.evaluate(look, to); if (!s.v || s.d < 8 || s.scene !== "play") break; await only(keysFor(s.v)); await wait(30); } while (Date.now() < end); await only([]); return !!s.v && s.d < 12; },
    talk: async (id) => { const n = await pg.evaluate((i) => { const q = Avalon19View.world.map.npcs.find((o) => o.id === i); return q && { x: q.x / 16 - 0.5, y: q.y / 16 - 0.5 }; }, id); if (!n) return false; await g.go(n.x, n.y); await clear(); await g.press("e"); return pg.evaluate(() => !document.getElementById("dlg").hidden); },
    fight: async (secs = 60) => { await clear(); const end = Date.now() + secs * 1000; let s, still = 0, was = [0, 0]; for (;;) { s = await pg.evaluate(look, "foe"); if (s.scene !== "play" || Date.now() > end || (s.kind === "boss" ? !s.boss : s.open) || !s.v) break;
      still = Math.hypot(s.x - was[0], s.y - was[1]) < 0.05 && s.d > 24 ? still + 1 : 0; was = [s.x, s.y]; const k = still > 12 ? [["d"], ["a"], ["s"], ["w"]][Math.floor(Math.random() * 4)] : keysFor(s.guarded && s.d < 26 ? s.v.map((n) => -n) : s.v);
      await only(s.d < 30 && !s.guarded ? [...k, "j"] : k); if (s.hp < 0.4) await pg.keyboard.press("q"); await wait(still > 12 ? 300 : 30); } await only([]); return g.state(); },
    exit: async (secs = 30) => { await clear(); const e = await pg.evaluate(() => { const q = Avalon19View.world.map.gate; return { x: q.x, y: Math.floor((q.y0 + q.y1) / 2) }; }), end = Date.now() + secs * 1000; let s; do { s = await pg.evaluate(look, { x: e.x * 16 + 8, y: e.y * 16 + 8 }); if (s.scene !== "play") break; await only(s.d < 24 ? ["d"] : keysFor(s.v)); await wait(30); } while (Date.now() < end); await only([]); return s.scene; },
    state: () => pg.evaluate(() => { const w = Avalon19View.world, q = Avalon19View.game, vis = (id) => { const e = document.getElementById(id); return e && !e.hidden ? e.innerText.trim() : null; }, r = { scene: w ? w.scene : "menu", level: q.level, gold: q.gold, potions: q.potions, weapon: q.weapon, unlocked: q.unlocked, cleared: q.cleared.length };
      if (w) { const m = w.map, p = w.player; Object.assign(r, { map: m.stage, kind: m.kind, hp: Math.round(p.hp) + "/" + p.hpMax, at: [+(p.x / 16).toFixed(1), +(p.y / 16).toFixed(1)], statuses: Object.keys(p.statuses).filter((k) => p.statuses[k]), alive: m.mobs.filter((o) => o.alive).length, kills: m.kills, target: m.target, gateOpen: m.gate.open, boss: m.boss.alive ? Math.round(m.boss.hp) + "/" + m.boss.hpMax : null, paused: !!w.paused, toast: w.toast }); }
      for (const id of ["dlg", "legend", "hud"]) { const t = vis(id); if (t) r[id] = t.slice(0, 700); } return r; }) };
  const timer = setTimeout(async () => { say("TIME UP", `${MAX / 1000}s`); await b.close(); process.exit(3); }, MAX);
  let code = 0; try { await loaded(); await require(test)(g); } catch (e) { code = 1; say("TEST BROKE", e.stack.slice(0, 600)); }
  clearTimeout(timer); fs.writeFileSync(path.join(out, "log.txt"), log.join("\n")); await b.close(); process.exit(code);
})();
