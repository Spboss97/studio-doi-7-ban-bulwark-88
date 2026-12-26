// Opens a boss page in a browser as a double click would and tries everything: node thu.cjs <page.html> <picture dir>
const {chromium} = require('playwright'), path = require('path'); (async () => {
  const [page_, out] = process.argv.slice(2, 4), b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']}), p = await b.newPage({viewport: {width: 1200, height: 720}}), bad = []; p.on('pageerror', e => bad.push(e.message)); p.on('console', m => m.type() === 'error' && bad.push(m.text()))
  const t = Date.now(); await p.goto('file://' + path.resolve(page_) + '?qa'); await p.waitForFunction(() => window.thuBoss, null, {timeout: 60000}); console.log('open', Date.now() - t, 'ms')
  const shot = async (n, i, f, o) => { const r = await p.evaluate(a => window.thuBoss(...a), [i, f, o || {}]); await p.screenshot({path: path.join(out, n + '.png')}); console.log(n, JSON.stringify(r)) }
  const n = await p.evaluate(() => document.querySelectorAll('#clip option').length), names = {}; for (let i = 0; i < n; i++) names[i] = await p.evaluate(i => window.thuBoss(i, .5).name, i); console.log(Object.values(names).join(' '))
  const id = k => +Object.keys(names).find(i => names[i] === k); for (const [k, f] of JSON.parse(process.argv[4] || '[["idle",0.2],["attack2",0.42]]')) if (names[id(k)]) await shot(k + '_' + Math.round(f * 100), id(k), f)
  await shot('xuong', id('idle'), .2, {joint: 'jaw', bend: 20, view: 4}); await shot('texture', id('idle'), .2, {part: 'M_la_reu', view: 0}); console.log('errors', bad); await b.close(); process.exit(bad.length ? 1 : 0)
})()
