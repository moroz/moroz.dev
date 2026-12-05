#!/usr/bin/env node
/**
 * Capture matched Light & Dark desktop screenshots of the live InDutch PWA
 * (https://indutch.app/app) using headless Chromium via Chrome DevTools Protocol,
 * mocking only /api/me* endpoints with realistic fictitious demo progress while
 * loading the real catalog and app assets from indutch.app.
 */

import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const ROOT = path.resolve(import.meta.dirname, "..");
const OUT_DIR = path.join(ROOT, ".cache", "portfolio-screenshots", "indutch");
fs.mkdirSync(OUT_DIR, { recursive: true });

const CHROMIUM = process.env.CHROMIUM_BIN || "/usr/bin/chromium";
const PORT = 9229;

function isoDay(daysAgo) {
  const d = new Date(Date.now() - daysAgo * 86400_000);
  return d.toISOString().slice(0, 10);
}

async function buildDemoFixtures() {
  const res = await fetch("https://indutch.app/api/catalog");
  if (!res.ok) throw new Error(`Failed to fetch catalog: ${res.status}`);
  const catalog = await res.json();

  const decks = catalog.decks ?? [];
  const d0 = decks[0];
  const d1 = decks[1];
  const d2 = decks[2];

  const deviceId = "00000000-0000-4000-8000-000000000001";
  const now = Date.now();
  const reviews = [];
  let seq = 1;

  const addReviews = (deck, count, baseDaysAgo) => {
    if (!deck?.cards) return;
    for (const card of deck.cards.slice(0, count)) {
      const daysAgo = (seq % 7) + baseDaysAgo;
      reviews.push({
        id: `019ad000-${String(seq++).padStart(4, "0")}-7000-8000-000000000001`,
        cardId: card.id,
        rating: 3, // Good
        reviewedAt: new Date(now - daysAgo * 86400_000 - 3600_000).toISOString(),
        deviceId,
      });
    }
  };

  addReviews(d0, Math.min(22, d0?.cards?.length ?? 0), 0);
  addReviews(d1, Math.min(14, d1?.cards?.length ?? 0), 1);
  addReviews(d2, Math.min(9, d2?.cards?.length ?? 0), 2);

  const xpValues = [180, 140, 210, 120, 195, 160, 145];
  const timeValues = [680, 920, 1140, 540, 840, 760, 720];

  const xpDays = xpValues.map((xp, i) => ({
    date: isoDay(i),
    deviceId,
    xp,
  }));

  const studyDays = timeValues.map((seconds, i) => ({
    date: isoDay(i),
    seconds,
  }));

  const mistakes = (d0?.cards ?? []).slice(0, 3).map((c) => ({
    cardId: c.id,
    missedAt: new Date(now - 2 * 86400_000).toISOString(),
  }));

  const favorites = (d0?.cards ?? []).slice(3, 8).map((c) => ({
    cardId: c.id,
    favorited: true,
    updatedAt: new Date(now - 86400_000).toISOString(),
  }));

  return {
    "/api/me": { username: "karol" },
    "/api/me/progress": {
      mistakes,
      xpDays,
      openingXp: 870,
      favorites,
      focusDeck: d0
        ? { deckId: d0.id, updatedAt: new Date(now - 3600_000).toISOString() }
        : undefined,
    },
    "/api/me/reviews": { reviews, hasMore: false },
    "/api/me/time": { days: studyDays },
  };
}

class CDPClient {
  constructor(ws) {
    this.ws = ws;
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();

    ws.addEventListener("message", (ev) => {
      const msg = JSON.parse(ev.data.toString());
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      } else if (msg.method) {
        const fns = this.listeners.get(msg.method) ?? [];
        for (const fn of fns) fn(msg.params);
      }
    });
  }

  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }

  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }
}

async function waitForWsUrl(port) {
  for (let i = 0; i < 40; i++) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}/json/list`);
      const list = await res.json();
      const page = list.find((t) => t.type === "page" && t.webSocketDebuggerUrl);
      if (page) return page.webSocketDebuggerUrl;
    } catch {
      // retry
    }
    await new Promise((r) => setTimeout(r, 250));
  }
  throw new Error("Timed out waiting for Chromium CDP endpoint");
}

async function main() {
  const fixtures = await buildDemoFixtures();

  const userDataDir = `/tmp/indutch-cdp-${process.pid}`;
  const proc = spawn(
    CHROMIUM,
    [
      "--headless=new",
      "--disable-gpu",
      `--remote-debugging-port=${PORT}`,
      `--user-data-dir=${userDataDir}`,
      "--window-size=1440,900",
      "--hide-scrollbars",
      "about:blank",
    ],
    { stdio: "ignore" },
  );

  try {
    const wsUrl = await waitForWsUrl(PORT);
    const ws = new WebSocket(wsUrl);
    await new Promise((resolve, reject) => {
      ws.addEventListener("open", resolve, { once: true });
      ws.addEventListener("error", reject, { once: true });
    });

    const cdp = new CDPClient(ws);
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    await cdp.send("Emulation.setDeviceMetricsOverride", {
      width: 1040,
      height: 720,
      deviceScaleFactor: 2,
      mobile: false,
    });

    // Intercept /api/me* requests and fulfill with demo fixtures
    await cdp.send("Fetch.enable", {
      patterns: [{ urlPattern: "https://indutch.app/api/me*" }],
    });
    cdp.on("Fetch.requestPaused", async (params) => {
      try {
        const u = new URL(params.request.url);
        const payload = fixtures[u.pathname] ?? {};
        const body = Buffer.from(JSON.stringify(payload)).toString("base64");
        await cdp.send("Fetch.fulfillRequest", {
          requestId: params.requestId,
          responseCode: 200,
          responseHeaders: [
            { name: "Content-Type", value: "application/json" },
            { name: "Cache-Control", value: "no-store" },
          ],
          body,
        });
      } catch (err) {
        console.error("Fetch handler error:", err);
      }
    });

    // Light mode first
    await cdp.send("Emulation.setEmulatedMedia", {
      features: [{ name: "prefers-color-scheme", value: "light" }],
    });
    await cdp.send("Page.navigate", { url: "https://indutch.app/app" });

    // Wait for catalog & home view to render
    for (let i = 0; i < 40; i++) {
      const res = await cdp.send("Runtime.evaluate", {
        expression: `document.body.innerText.includes("In progress") || document.body.innerText.includes("Choose a category")`,
        returnByValue: true,
      });
      if (res.result?.value === true) break;
      await new Promise((r) => setTimeout(r, 250));
    }
    await new Promise((r) => setTimeout(r, 700));

    const lightShot = await cdp.send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(
      path.join(OUT_DIR, "pwa_desktop_light.png"),
      Buffer.from(lightShot.data, "base64"),
    );

    // Switch to dark mode (exact same view!)
    await cdp.send("Emulation.setEmulatedMedia", {
      features: [{ name: "prefers-color-scheme", value: "dark" }],
    });
    await cdp.send("Runtime.evaluate", {
      expression: `document.documentElement.classList.add("dark");`,
    });
    await new Promise((r) => setTimeout(r, 500));

    const darkShot = await cdp.send("Page.captureScreenshot", { format: "png" });
    fs.writeFileSync(
      path.join(OUT_DIR, "pwa_desktop_dark.png"),
      Buffer.from(darkShot.data, "base64"),
    );

    ws.close();
    console.log("Captured InDutch desktop PWA screenshots (light & dark)!");
  } finally {
    proc.kill("SIGTERM");
    await new Promise((r) => setTimeout(r, 400));
    fs.rmSync(userDataDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 150 });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
