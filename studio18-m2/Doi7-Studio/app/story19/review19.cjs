"use strict";
// One picture for each map to check where one can walk: green line = the edge of the open ground, red = closed by the painting, blue = liquid, gold = bridge over it, orange = obstacles the game adds,
// yellow = people, blue = Cai's start, white = the exit. Usage: node review19.cjs GAME.html OUTDIR [FROM TO]
const fs = require("fs"), path = require("path"), { chromium } = require("./edge19.cjs");
const [html, out, from = "1", to = "100"] = process.argv.slice(2);
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch(), page = await (await browser.newContext({ viewport: { width: 1280, height: 720 } })).newPage(); let n = 0;
  await page.goto("file:///" + path.resolve(html).replace(/\\/g, "/").replace(/^\//, "")); await page.waitForFunction(() => !!window.Avalon19View, null, { timeout: 30000 });
  for (let s = +from; s <= +to; s++) {
    await page.evaluate((s) => { Avalon19View.bgPic(s); }, s); await page.waitForFunction((s) => { const p = Avalon19View.bgPic(s); return !p || p.done; }, s, { timeout: 20000 });
    const url = await page.evaluate((s) => {
      const A = Avalon19, V = Avalon19View, w = A.startMap(V.game, s), m = w.map, U = 32, c = document.createElement("canvas"); c.width = A.W * U; c.height = A.H * U; const g = c.getContext("2d"), pic = V.bgPic(s);
      if (pic && pic.ok) { const im = pic.img, k = Math.max(c.width / im.width, c.height / im.height); g.drawImage(im, (c.width - im.width * k) / 2, (c.height - im.height * k) / 2, im.width * k, im.height * k); }
      const cellAt = (a, x, y) => !!a && !!a[Math.floor(y * A.TILE / 2) * A.W * A.TILE / 2 + Math.floor(x * A.TILE / 2)], hard = (x, y) => !!m.shut[Math.floor(y) * A.W + Math.floor(x)] && !m.soft[Math.floor(y) * A.W + Math.floor(x)];
      const story = m.kind === "story", closed = (x, y) => cellAt(m.bridge, x, y) ? false : cellAt(m.wet, x, y) ? true : m.soft[Math.floor(y) * A.W + Math.floor(x)] && !(story && x < A.CAMP_W + 1) ? false : story && x < A.CAMP_W + 1 ? m.walls.some(([a, b, d, e]) => x > a && x < d && y > b && y < e) || !!m.solid[Math.floor(y) * A.W + Math.floor(x)] : hard(x, y) || (!m.props.some((q) => q.x === Math.floor(x) && q.y === Math.floor(y)) && !m.feat[Math.floor(y) * A.W + Math.floor(x)] && !!m.solid[Math.floor(y) * A.W + Math.floor(x)]);
      const z = 4, C = c.width / z, R = c.height / z, open = new Uint8Array(C * R);
      { const k0 = Math.floor(w.player.x * U / A.TILE / z) + Math.floor((w.player.y + A.FEET) * U / A.TILE / z) * C, q = [k0]; open[k0] = 1;   // only what Cai can really reach counts as open
        while (q.length) { const k = q.pop(), i = k % C, j = (k / C) | 0; for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) if (a >= 0 && b >= 0 && a < C && b < R && !open[b * C + a] && !closed((a + 0.5) * z / U, (b + 0.5) * z / U)) { open[b * C + a] = 1; q.push(b * C + a); } } }
      const at = (i, j) => i < 0 || j < 0 || i >= C || j >= R || !open[j * C + i];
      for (let j = 0; j < c.height / z; j++) for (let i = 0; i < c.width / z; i++) { if (at(i, j)) { g.fillStyle = cellAt(m.wet, (i + 0.5) * z / U, (j + 0.5) * z / U) ? "rgba(0,110,255,.5)" : "rgba(255,0,0,.2)"; g.fillRect(i * z, j * z, z, z); } else if (cellAt(m.bridge, (i + 0.5) * z / U, (j + 0.5) * z / U)) { g.fillStyle = "rgba(255,215,0,.4)"; g.fillRect(i * z, j * z, z, z); } else if (at(i - 1, j) || at(i + 1, j) || at(i, j - 1) || at(i, j + 1)) { g.fillStyle = "#3cff5a"; g.fillRect(i * z, j * z, z, z); } }
      g.lineWidth = 2; g.strokeStyle = "rgba(255,150,30,.9)"; for (const q of m.props) g.strokeRect(q.x * U + 5, q.y * U + 5, U - 10, U - 10);
      g.font = "700 15px sans-serif"; const dot = (o, col, t) => { const x = o.x * U / A.TILE, y = (o.y + A.FEET) * U / A.TILE; g.fillStyle = col; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); g.strokeStyle = "#000"; g.stroke(); g.lineWidth = 3; g.strokeText(t, x + 9, y + 5); g.fillText(t, x + 9, y + 5); g.lineWidth = 2; };
      for (const q of m.npcs) dot(q, "#ffe94a", q.id); dot(w.player, "#59b8ff", "Cai"); if (m.gate.x > 0) { g.strokeStyle = "#fff"; g.strokeRect(m.gate.x * U, m.gate.y0 * U, U, (m.gate.y1 - m.gate.y0 + 1) * U); }
      g.font = "10px sans-serif"; g.fillStyle = "#ff0"; for (let x = 0; x < A.W; x += 2) { g.fillText(x, x * U + 1, 10); g.fillRect(x * U, 0, 1, 6); } for (let y = 0; y < A.H; y += 2) { g.fillText(y, 1, y * U + 10); g.fillRect(0, y * U, 6, 1); }
      g.font = "700 22px sans-serif"; g.fillText("MAP " + s, 60, 26); return c.toDataURL("image/jpeg", 0.85); }, s);
    fs.writeFileSync(path.join(out, "kt" + String(s).padStart(3, "0") + ".jpg"), Buffer.from(url.split(",")[1], "base64")); n++;
  }
  await browser.close(); console.log("REVIEW19 " + n + " pictures in " + out);
})().catch((e) => { console.error(e); process.exit(1); });
