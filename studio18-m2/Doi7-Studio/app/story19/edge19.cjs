// The few Playwright calls ui19.cjs needs, spoken straight to Edge or Chrome over its debugging port: nothing to install on Windows.
const { spawn } = require("child_process"), fs = require("fs"), os = require("os"), path = require("path");
const PLACES = [process.env.DOI7_BROWSER, "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe", "C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe", "/opt/pw-browsers/chromium"];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const KEYS = { Enter: [13, "Enter", "\r"], Escape: [27, "Escape"], d: [68, "KeyD", "d"], r: [82, "KeyR", "r"], e: [69, "KeyE", "e"], j: [74, "KeyJ", "j"], k: [75, "KeyK", "k"], q: [81, "KeyQ", "q"], p: [80, "KeyP", "p"], m: [77, "KeyM", "m"],
  w: [87, "KeyW", "w"], a: [65, "KeyA", "a"], s: [83, "KeyS", "s"], 1: [49, "Digit1", "1"], 2: [50, "Digit2", "2"], " ": [32, "Space", " "], Shift: [16, "ShiftLeft"],
  ArrowLeft: [37, "ArrowLeft"], ArrowUp: [38, "ArrowUp"], ArrowRight: [39, "ArrowRight"], ArrowDown: [40, "ArrowDown"] };
function wire(url) {   // one debugging socket: numbered calls and events
  const ws = new WebSocket(url), wait = new Map(), on = []; let n = 0;
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { const w = wait.get(d.id); wait.delete(d.id); d.error ? w[1](new Error(d.error.message)) : w[0](d.result); } else on.forEach((f) => f(d)); };
  const send = (method, params = {}) => new Promise((a, b) => { wait.set(++n, [a, b]); ws.send(JSON.stringify({ id: n, method, params })); });
  return new Promise((a, b) => { ws.onopen = () => a({ send, on, close: () => ws.close() }); ws.onerror = () => b(new Error("no debugging socket")); });
}
async function launch() {
  const exe = PLACES.find((p) => p && fs.existsSync(p)); if (!exe) throw new Error("no Edge or Chrome found");
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "edge19-")), root = process.platform === "linux" ? ["--no-sandbox"] : [];
  const p = spawn(exe, ["--headless=new", "--remote-debugging-port=0", "--user-data-dir=" + dir, "--no-first-run", "--mute-audio", ...(process.env.DOI7_GPU ? [] : ["--disable-gpu"]), "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "--disable-features=CalculateNativeWinOcclusion", ...root, "about:blank"], { stdio: "ignore" });
  const f = path.join(dir, "DevToolsActivePort"); for (let i = 0; i < 100 && !fs.existsSync(f); i++) await sleep(100);
  await sleep(200); const [port, tail] = fs.readFileSync(f, "utf8").trim().split("\n"), main = await wire(`ws://127.0.0.1:${port}${tail}`);
  const newPage = async (view, front) => {
    const { targetId } = await main.send("Target.createTarget", { url: "about:blank", newWindow: true, width: view.width, height: view.height });
    const c = await wire(`ws://127.0.0.1:${port}/devtools/page/${targetId}`);
    await c.send("Page.enable"); await c.send("Runtime.enable"); await c.send("Emulation.setDeviceMetricsOverride", { ...view, deviceScaleFactor: 1, mobile: false }); await c.send("Emulation.setFocusEmulationEnabled", { enabled: true });
    if (front) setInterval(() => c.send("Page.bringToFront").catch(() => {}), 1000).unref();   // a page left behind is slowed to one frame a second
    const evaluate = async (fn, arg) => { const r = await c.send("Runtime.evaluate", { expression: `(${fn})(${JSON.stringify(arg)})`, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error((r.exceptionDetails.exception || {}).description || r.exceptionDetails.text); return r.result.value; };
    const key = (type, k) => { const [code, name, text] = KEYS[k]; return c.send("Input.dispatchKeyEvent", { type: type === "keyDown" && !text ? "rawKeyDown" : type, key: k, code: name, windowsVirtualKeyCode: code, ...(type === "keyDown" && text ? { text } : {}) }); };
    const mouse = { click: async (x, y) => { for (const type of ["mousePressed", "mouseReleased"]) await c.send("Input.dispatchMouseEvent", { type, x, y, button: "left", clickCount: 1 }); } };
    const screenshot = async ({ path: to }) => fs.writeFileSync(to, Buffer.from((await c.send("Page.captureScreenshot", { format: "png" })).data, "base64"));
    const pg = { evaluate, mouse, screenshot, waitForTimeout: sleep,
      on: (what, f) => { if (what === "pageerror") c.on.push((d) => { if (d.method === "Runtime.exceptionThrown") { const x = d.params.exceptionDetails; f(new Error((x.exception || {}).description || x.text)); } }); },
      goto: async (url) => { const loaded = new Promise((r) => c.on.push((d) => { if (d.method === "Page.loadEventFired") r(); })); await c.send("Page.navigate", { url }); await loaded; },
      waitForFunction: async (fn, arg, { timeout }) => { const end = Date.now() + timeout; for (;;) { if (await evaluate(fn, arg).catch(() => false)) return; if (Date.now() > end) throw new Error("timeout"); await sleep(60); } },
      keyboard: { down: (k) => key("keyDown", k), up: (k) => key("keyUp", k), press: async (k) => { await key("keyDown", k); await sleep(40); await key("keyUp", k); } } };
    return pg;
  };
  return { newContext: async ({ viewport, front }) => ({ newPage: () => newPage(viewport, front) }),
    close: async () => { const gone = new Promise((r) => p.on("exit", r)); await main.send("Browser.close").catch(() => {}); await Promise.race([gone, sleep(4000)]); try { fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* the browser still holds a file: Windows cleans its temp folder */ } } };
}
module.exports = { chromium: { launch } };
