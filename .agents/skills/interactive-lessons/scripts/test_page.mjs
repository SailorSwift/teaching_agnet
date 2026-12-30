// Opens a page in headless Chrome and uses it: phone, laptop, projector and dark mode.
// Presses every button, moves every slider to both ends, and saves before/after pictures.
// Usage: node test_page.mjs <page.html> <folder for pictures>      Needs Node 22+ and Google Chrome.
import { spawn } from "node:child_process";
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const [page, out] = process.argv.slice(2);
if (!page || !out) { console.log("Usage: node test_page.mjs <page.html> <folder for pictures>"); process.exit(2); }
mkdirSync(out, { recursive: true });
const profile = mkdtempSync(join(tmpdir(), "lesson-test-"));
const chrome = spawn(process.env.CHROME || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--disable-gpu", "--hide-scrollbars", "--disable-background-timer-throttling", "--disable-renderer-backgrounding", "--disable-backgrounding-occluded-windows", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const problems = [];

// Runs inside the page. Returns plain-language problems.
function inspect(where) {
  const bad = [], shown = (e) => e.checkVisibility() && e.getClientRects().length;
  const name = (e) => `${e.tagName.toLowerCase()} "${(e.textContent || e.id || "").trim().slice(0, 40)}"`;
  if (document.documentElement.scrollWidth > innerWidth + 1) bad.push(`page scrolls sideways (${document.documentElement.scrollWidth} px wide)`);
  const junk = document.body.innerText.match(/\b(NaN|undefined|Infinity|null|\[object)\b/); if (junk) bad.push(`shows "${junk[0]}"`);
  for (const p of document.querySelectorAll("svg [d], svg [x1], svg [cx]")) if (/NaN|undefined/.test(p.outerHTML)) { bad.push("chart has a broken shape"); break; }
  for (const b of document.querySelectorAll("button, input, select, nav a, summary")) if (shown(b)) { const r = b.getBoundingClientRect(); if (r.height < 39) bad.push(`tap target too small (${Math.round(r.height)} px): ${name(b)}`); }
  for (const t of document.querySelectorAll("svg text")) if (shown(t)) { const r = t.getBoundingClientRect(); if (r.left < -1 || r.right > innerWidth + 1) bad.push(`chart label cut off: ${name(t)}`); if (parseFloat(getComputedStyle(t).fontSize) < 12) bad.push(`chart label too small: ${name(t)}`); }
  for (const s of document.querySelectorAll("svg")) { const v = [...s.querySelectorAll("text")].filter(shown).map((t) => [t, t.getBoundingClientRect()]);
    for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { const [a, p] = v[i], [b, q] = v[j]; if (p.left < q.right - 1 && q.left < p.right - 1 && p.top < q.bottom - 4 && q.top < p.bottom - 4) bad.push(`chart labels overlap: ${name(a)} and ${name(b)}`); } }
  const cv = document.createElement("canvas").getContext("2d", { willReadFrequently: true });
  const rgba = (c) => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); return [...cv.getImageData(0, 0, 1, 1).data]; };
  const lum = (c) => { const [r, g, b] = c.map((v) => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const seen = new Set(), walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walk.nextNode()) { const e = walk.currentNode.parentElement; if (!walk.currentNode.data.trim() || seen.has(e) || !shown(e) || e.closest("script,style,noscript,:disabled")) continue; seen.add(e);
    const st = getComputedStyle(e); let n = e, bg; while (n && (bg = rgba(getComputedStyle(n).backgroundColor))[3] < 255) n = n.parentElement; if (!n) bg = [255, 255, 255, 255];
    const a = lum(rgba(e.closest("svg") ? st.fill : st.color)), b = lum(bg), ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05), size = parseFloat(st.fontSize);
    if (ratio < (size >= 24 || (size >= 18.66 && st.fontWeight >= 700) ? 3 : 4.5)) bad.push(`text hard to read (contrast ${ratio.toFixed(1)}): ${name(e)}`); }
  return [...new Set(bad)].map((b) => `${where}: ${b}`);
}

async function run() {
  const url = await new Promise((ok, no) => { let log = ""; chrome.stderr.on("data", (d) => { const m = (log += d).match(/ws:\/\/\S+/); if (m) ok(m[0]); }); chrome.on("error", no); setTimeout(() => no(new Error("Chrome did not start")), 15000).unref(); });
  const ws = new WebSocket(url), waiting = new Map(), listeners = []; let id = 0;
  await new Promise((ok) => ws.addEventListener("open", ok));
  ws.addEventListener("message", (e) => { const m = JSON.parse(e.data); if (m.id) { const [ok, no] = waiting.get(m.id); waiting.delete(m.id); m.error ? no(new Error(m.error.message)) : ok(m.result); } else listeners.forEach((l) => l(m)); });
  const send = (method, params = {}, sessionId) => new Promise((ok, no) => { waiting.set(++id, [ok, no]); ws.send(JSON.stringify({ id, method, params, sessionId })); });

  const views = [["phone", 375, 812, "light"], ["laptop", 1280, 800, "light"], ["projector", 1920, 1080, "light"], ["dark", 1280, 800, "dark"], ["phone-dark", 375, 812, "dark"]];
  await Promise.all(views.map(async ([name, width, height, scheme]) => {
    const { targetId } = await send("Target.createTarget", { url: "about:blank" });
    const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
    const s = (m, p) => send(m, p, sessionId);
    const js = async (code) => { const r = await s("Runtime.evaluate", { expression: code, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
    let loaded; const ready = new Promise((ok) => { loaded = ok; });
    listeners.push((m) => { if (m.sessionId !== sessionId) return;
      if (m.method === "Page.loadEventFired") loaded();
      if (m.method === "Runtime.exceptionThrown") problems.push(`${name}: script error: ${m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text}`);
      if (m.method === "Runtime.consoleAPICalled" && m.params.type === "error") problems.push(`${name}: console error`);
      if (m.method === "Network.loadingFailed") problems.push(`${name}: a file failed to load`);
      if (m.method === "Network.requestWillBeSent" && /^(https?|wss?):/.test(m.params.request.url)) problems.push(`${name}: calls an outside site: ${m.params.request.url}`); });
    await Promise.all(["Page.enable", "Runtime.enable", "Network.enable"].map((m) => s(m)));
    await s("Emulation.setDeviceMetricsOverride", { width, height, deviceScaleFactor: 1, mobile: width < 700 });
    await s("Emulation.setEmulatedMedia", { features: [{ name: "prefers-color-scheme", value: scheme }, { name: "prefers-reduced-motion", value: "reduce" }] });
    await s("Page.navigate", { url: pathToFileURL(resolve(page)).href }); await ready;
    const pause = () => js("new Promise(r => setTimeout(r, 120))");
    const shoot = async (tag) => { await js("scrollTo(0,0)"); await pause(); const h = await js("document.documentElement.scrollHeight"); const { data } = await s("Page.captureScreenshot", { format: "png", captureBeyondViewport: true, clip: { x: 0, y: 0, width, height: Math.min(h, 12000), scale: 1 } }); writeFileSync(join(out, `${name}-${tag}.png`), Buffer.from(data, "base64")); };
    const look = async (when) => problems.push(...await js(`(${inspect})(${JSON.stringify(`${name}, ${when}`)})`));
    await pause(); await look("on arrival"); await shoot("1-arrival");
    const pressed = await js(`(async () => { const wait = () => new Promise(r => setTimeout(r, 30)), done = new Set(); let more = true;
      while (more) { more = false; for (const b of document.querySelectorAll("button")) if (!done.has(b) && b.checkVisibility() && !b.disabled) { done.add(b); b.click(); more = true; await wait(); } } return done.size; })()`);
    const never = await js(`[...document.querySelectorAll("button")].filter(b => !b.checkVisibility()).map(b => b.textContent.trim())`);
    never.forEach((b) => problems.push(`${name}: button never became reachable: "${b}"`));
    await js(`document.querySelectorAll("details").forEach(d => d.open = true)`); await pause(); await look("after every button");
    const sliders = await js(`document.querySelectorAll("input[type=range]").length`);
    for (const end of sliders ? ["min", "max"] : []) { await js(`document.querySelectorAll("input[type=range]").forEach(r => { r.value = r[${JSON.stringify(end)}]; r.dispatchEvent(new Event("input", { bubbles: true })); })`); await pause(); await look(`sliders at ${end}`); }
    await js(`document.querySelectorAll("input[type=range]").forEach(r => { r.value = r.defaultValue; r.dispatchEvent(new Event("input", { bubbles: true })); })`);
    await shoot("2-used");
    if (name === "laptop") console.log(`pressed ${pressed} buttons, moved ${sliders} sliders to both ends`);
  }));
  ws.close();
}

const timer = setTimeout(() => { console.log("FIX  test took over 60 seconds"); chrome.kill(); process.exit(1); }, 60000);
try { await run(); } catch (e) { problems.push(`test stopped: ${e.message}`); }
clearTimeout(timer);
await new Promise((ok) => { chrome.on("exit", ok); chrome.kill(); setTimeout(ok, 5000).unref(); });
rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
[...new Set(problems)].forEach((p) => console.log("FIX ", p));
console.log(`${page}: ${new Set(problems).size} to fix. Pictures in ${out}`);
process.exit(problems.length ? 1 : 0);
