import fs from "node:fs";

const cdpPort = process.env.CDP_PORT || "9222";
const targetUrl = process.env.TARGET_URL || "http://127.0.0.1:8502";
const outputPath = process.env.OUTPUT_PATH || "/home/ubuntu/bach-bwv-explorer/mobile_safari_390x844.png";
const section = process.env.SECTION || "";
const width = Number(process.env.VIEWPORT_WIDTH || 390);
const height = Number(process.env.VIEWPORT_HEIGHT || 844);

const targets = await fetch(`http://127.0.0.1:${cdpPort}/json`).then((r) => r.json());
const page = targets.find((item) => item.type === "page");
if (!page) throw new Error("No Chrome page target found.");

const ws = new WebSocket(page.webSocketDebuggerUrl);
const pending = new Map();
let messageId = 0;

ws.addEventListener("message", (event) => {
  const payload = JSON.parse(event.data);
  if (payload.id && pending.has(payload.id)) {
    const { resolve, reject } = pending.get(payload.id);
    pending.delete(payload.id);
    if (payload.error) reject(new Error(payload.error.message));
    else resolve(payload.result);
  }
});

await new Promise((resolve, reject) => {
  ws.addEventListener("open", resolve, { once: true });
  ws.addEventListener("error", reject, { once: true });
});

function send(method, params = {}) {
  const id = ++messageId;
  ws.send(JSON.stringify({ id, method, params }));
  return new Promise((resolve, reject) => pending.set(id, { resolve, reject }));
}

await send("Emulation.setDeviceMetricsOverride", {
  width,
  height,
  deviceScaleFactor: 3,
  mobile: true,
  screenWidth: width,
  screenHeight: height,
});
await send("Emulation.setUserAgentOverride", {
  userAgent: "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1",
  platform: "iPhone",
});
const sectionAliases = {
  "🔍 Search & Detail": "search",
  "📊 Interactive Charts": "charts",
  "🔀 Pivot Table": "pivot",
  "📑 Cross Report": "cross",
  "🎧 Listening Tracker": "tracker",
};
const requestedUrl = section
  ? `${targetUrl}${targetUrl.includes("?") ? "&" : "?"}section=${sectionAliases[section]}`
  : targetUrl;

await send("Page.enable");
await send("Page.navigate", { url: requestedUrl });
await new Promise((resolve) => setTimeout(resolve, 14000));

const layout = await send("Page.getLayoutMetrics");
const diagnostics = await send("Runtime.evaluate", {
  expression: `(() => {
    const rect = (selector) => {
      const el = document.querySelector(selector);
      if (!el) return null;
      const r = el.getBoundingClientRect();
      return { x: r.x, y: r.y, width: r.width, height: r.height };
    };
    return JSON.stringify({
      innerWidth: window.innerWidth,
      innerHeight: window.innerHeight,
      scrollX: window.scrollX,
      docScrollWidth: document.documentElement.scrollWidth,
      bodyScrollWidth: document.body.scrollWidth,
      sidebar: rect('[data-testid="stSidebar"]'),
      main: rect('[data-testid="stMain"]'),
      mainBlock: rect('[data-testid="stMainBlockContainer"]'),
      scrollContainers: ['[data-testid="stAppViewContainer"]', '[data-testid="stMain"]', '[data-testid="stMainBlockContainer"]'].map((selector) => {
        const el = document.querySelector(selector);
        return el ? { selector, scrollLeft: el.scrollLeft, scrollWidth: el.scrollWidth, clientWidth: el.clientWidth } : null;
      }),
      mainAncestors: (() => {
        const out = [];
        let el = document.querySelector('[data-testid="stMainBlockContainer"]');
        while (el && out.length < 6) {
          const r = el.getBoundingClientRect();
          out.push({ tag: el.tagName, testid: el.dataset?.testid || null, class: el.className?.toString().slice(0, 80), x: r.x, scrollLeft: el.scrollLeft || 0 });
          el = el.parentElement;
        }
        return out;
      })(),
      horizontalBlocks: [...document.querySelectorAll('[data-testid="stHorizontalBlock"]')].slice(0, 3).map((el) => {
        const r = el.getBoundingClientRect();
        return { x: r.x, width: r.width };
      }),
    });
  })()`,
  returnByValue: true,
});
const screenshot = await send("Page.captureScreenshot", {
  format: "png",
  fromSurface: true,
  captureBeyondViewport: false,
});
fs.writeFileSync(outputPath, Buffer.from(screenshot.data, "base64"));

console.log(JSON.stringify({
  outputPath,
  viewport: { width, height },
  section: section || "Search & Detail",
  contentSize: layout.contentSize,
  layoutViewport: layout.cssLayoutViewport,
  diagnostics: JSON.parse(diagnostics.result.value),
}, null, 2));
ws.close();
process.exit(0);
