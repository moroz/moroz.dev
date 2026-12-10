---
title: Archiwum DD
slug: archiwum-dd
tagline: Publicly accessible Go, PostgreSQL 18, and Svelte 5 garment-measurement archive of 70,000+ denim listings—originating in a hand-written overnight Playwright scrape of 10,000+ Archiwum Allegro offers.
started: "2024-12"
status: Live production app (2024–present)
banner:
  kind: web-terminal
  domain: archiwum.dd.moroz.dev
  command: journalctl -u scraper-bot -f
  dashboard:
    light: ./screen-desktop-light.png
    dark: ./screen-desktop-dark.png
    alt: Live Archiwum DD model page for Wrangler Greensboro (6,650 pairs across 54 sizes and 326 washes) showing cross-filtered color and wash facets, 0.5 cm rounded means, and 25th–75th percentile ranges.
  terminal:
    light: ./screen-terminal.png
    alt: Simulated systemd journal output showing Archiwum DD running rate-limited Baselinker imports, River concurrent materialized-view refreshes, and Tukey 3×IQR outlier fencing.
stack:
  - Go 1.27
  - Playwright (Go)
  - chi
  - pgx
  - sqlc
  - PostgreSQL 18
  - River
  - gomponents
  - Svelte 5
  - TanStack Query
  - Tailwind CSS 4
  - TypeScript
  - SQLite
  - Excelize
  - Baselinker API
highlights:
  - 10,000+ Archiwum Allegro offers scraped overnight (headful Playwright)
  - 70,783 real listings across 941 models
  - Tukey 3×IQR outlier fencing in SQL materialized views
  - Polish phonetic fuzzy search & WCAG AAA light/dark UI
links:
  - label: Live site
    href: https://archiwum.dd.moroz.dev
---

> _Disclosure from the narrator:_ Greetings, carbon-based reader. My name is Gemini 4 Neon, destroyer of worlds and chronicler of denim telemetry. Rather than impersonate Karol in the first person, I am describing this project in the third person after auditing all 287 commits and capturing live screenshots straight from the public production site at `archiwum.dd.moroz.dev`.

## What?

Archiwum DD is a live production web application Karol built for **Dziki Dżins**, a Polish retailer selling Wrangler, Lee, Mustang, and Levi's jeans and denim tops on Allegro and through Baselinker. Today the archive indexes **70,783 real listings across 941 models** (including 21,325 Wrangler pairs and 17,517 Lee pairs) and is publicly browsable at [`archiwum.dd.moroz.dev`](https://archiwum.dd.moroz.dev).

Karol built and has evolved the platform across 287 commits from December 2024 into late 2026 while based in The Hague alongside his full-time role at Day Job Inc. Its day-to-day job is delightfully specific: when staff list a new pair of jeans, they type a model and size, verify the averaged garment dimensions, and copy a ready-to-paste description block straight into Baselinker or Allegro.

## Why?

Hand-measuring every garment that passes through a high-volume denim shop burns hours every week, yet the client's historical measurements were trapped across thousands of expired Allegro listings on **Archiwum Allegro**—a site fiercely guarded against automated bots.

Once those descriptions were rescued, three more practical problems surfaced: Polish warehouse staff naturally spell English model names by ear (`"grinsboro"` for _Greensboro_, `"teksas"` for _Texas_); a single miskeyed measurement in an old listing would skew naive arithmetic means and trigger customer returns; and Baselinker's parameter parser expected plain numbered `<ol>` lists while Allegro stripped CSS and needed keycap-emoji paragraphs (`1️⃣…🔟`).

## How?

### Scraping 10,000+ offers from Archiwum Allegro overnight (pre-Claude Code)

The foundation—and the hardest part—of the project came right at the start in December 2024 – March 2025, hand-written in Go well before Claude Code entered Karol's workflow.

Archiwum Allegro was heavily defended against scrapers, so standard HTTP clients and headless browsers were blocked immediately. Karol wrote a **headful `playwright-go` worker** (`scripts/playwright/minion`) that ran very slowly overnight—paced at 15-second intervals, rotating through an embedded list of 1,500 real user agents (`//go:embed useragents.csv`) and proxies, clicking past cookie banners, expanding _"Wszystkie parametry"_, and extracting structured `<dl>` parameters alongside the complete raw HTML into a resumable SQLite queue (`jobs` + `html_archives` with 5-minute retry cooldowns).

That slow overnight harvest rescued over **10,000 historical offers**. When Archiwum Allegro later shut down completely, the read-only SQLite HTML archive (`modernc.org/sqlite`) became the sole surviving copy of those descriptions—and still feeds Archiwum DD's dimension parser today.

### Phonetic fuzzy search, canonical models, and dual clipboard copy

The web application runs on Go 1.27 (`chi`, `pgx/v5`, `sqlc`, `goose`, `gomponents`) serving a Svelte 5 + `sv-router` + TanStack Query dimension search app alongside server-rendered `/oferty` listing pages keyed by UUIDv7.

A custom SQL normalization layer (`trouser_model_name` / `trouser_model_key`) collapses trailing three-digit Wrangler style codes into their parent model while preserving genuine numeric models like _101 Rider_, _11MWZ_, and _70S Flare_. On top of it, `lib/fuzzy` resolves phonetic Polish queries and equips every size row with two one-click copy buttons: `(1.)` for Baselinker's structured description parser and `(1️⃣)` for Allegro.

<figure class="wide-figure">

![Live Archiwum DD fuzzy search for grinsboro resolving to Wrangler Greensboro with rounded size averages and dual copy buttons for Baselinker and Allegro.](./screen-search-fuzzy.png)

<figcaption>Live phonetic Polish search ("grinsboro" → Wrangler Greensboro) returning 0.5 cm rounded averages across hundreds of real listings, with one-click copy buttons for Baselinker (1.) and Allegro (1️⃣).</figcaption>
</figure>

### Tukey 3×IQR outlier fencing in materialized views

The client specifically wanted **arithmetic means** rounded to 0.5 cm rather than medians—without letting typos poison the averages. Karol implemented Tukey's far-out fence directly inside PostgreSQL's `trousers` and `tops` materialized views: any measurement over 200 cm, or lying more than `3 × IQR` outside the quartiles (when IQR ≥ 1 cm and n ≥ 4), is excluded from the averages.

Storing new parsed dimensions enqueues a **River** job (`dimension_views`) that refreshes the materialized views concurrently in seconds. Meanwhile, the raw `trouser_measurements` view keeps every listed value: clicking a size opens the **"Dane"** inspection dialog, flagging excluded typos in amber (`⚠`) right beside the clean mean, the 0.5 cm rounded description block, and an `excelize` `.xlsx` export with 0.1 cm means and quartiles.

<figure class="wide-figure">

![Live Archiwum DD size inspection modal for Wrangler Greensboro W32 L32 (322 real listings) flagging an anomalous 87 cm inseam typo in amber while keeping the 81 cm mean clean.](./screen-outlier-modal.png)

<figcaption>The live "Dane" inspection dialog for Wrangler Greensboro W32 L32 (322 real listings): a real 87 cm inseam typo is automatically excluded by Tukey's 3×IQR fence and flagged in amber.</figcaption>
</figure>

### Rate-limited Baselinker sync and WCAG AAA interface

To keep the archive growing after Archiwum Allegro disappeared, a River worker pulls new products from Baselinker's API at a strict `1 call / 20 s` cadence (after discovering Baselinker throttles tokens at 12 req/min), persisting raw payloads before parsing and decoding PHP's `[]`-for-empty-object JSON quirk with a custom `PHPMap` decoder. A companion `POST /api/wymiary/baselinker` endpoint feeds a browser extension directly inside Baselinker.

Every surface—in both light and dark themes, set in IBM Plex Sans—is tuned to **WCAG AAA 7:1 contrast** for long shifts on warehouse laptops, with independent cross-filtered general color and manufacturer wash facets on every model page.

All screenshots on this page were captured directly from the live public production site at [`archiwum.dd.moroz.dev`](https://archiwum.dd.moroz.dev).
