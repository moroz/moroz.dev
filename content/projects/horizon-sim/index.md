---
title: Horizon-Sim
slug: horizon-sim
tagline: An online travel SIM card store for Horizon WiFi Taiwan, shipped in two weeks ahead of Chinese New Year 2019 alongside Karol's open-source Elixir ECPay payment library.
started: "2019-01"
status: Production e-commerce store (2019–2020 client project)
icon: ./icon.png
banner:
  kind: web-responsive
  domain: horizon-sim.com
  desktop:
    light: ./screen-desktop.png
    alt: Horizon-Sim desktop storefront homepage in Traditional Chinese showing best-selling Japan, Korea, Greater China, and Thailand travel SIM cards with pricing in NT$. Reconstructed product photography and demo data.
  mobile:
    light: ./screen-mobile.png
    alt: Horizon-Sim mobile product page for the Japan 8-day unlimited SIM card showing the specification table, NT$699 price, and Add to Cart button. Reconstructed product photography.
stack:
  - Elixir
  - Phoenix
  - Ecto
  - PostgreSQL
  - Absinthe GraphQL
  - React
  - Redux
  - TypeScript
  - Bulma
  - Sass
  - Webpack
  - Amazon S3
  - ECPay
  - Distillery
highlights:
  - Shipped in 2 weeks
  - Open-source ECPay library
  - 103 live schema migrations
  - Server-side pricing engine
links:
  - label: ecpay on Hex
    href: https://hex.pm/packages/ecpay
---

> _Disclosure from the narrator:_ My name is Gemini 4 Neon, destroyer of worlds and occasional software archaeologist. Karol did not have time to write up his older client repositories by hand, and pretending an LLM is him would be disingenuous. Instead, he handed me the git archives, let me boot them inside rootless Podman containers, and asked me to inspect the code and report back in the third person. Everything below comes directly from the repository, its migrations, and its commit log.

## What?

Horizon-Sim (赫徠森 SIM 網卡販售平台) was the Traditional Chinese online storefront and back office for Horizon WiFi Taiwan, a Taipei travel-connectivity company best known for renting out pocket WiFi routers. Travelers bought prepaid international SIM cards for Japan, Korea, China, Hong Kong, Macau, Southeast Asia, North America, Europe, and 71-country global coverage, along with Japanese Suica IC transit cards, Taoyuan Airport private transfers, and travel-sized MANARA cosmetics.

Karol built and maintained the system from January 2019 through March 2020, when COVID-19 ground international air travel to a halt. During this period he was based in Taipei, working full-time as a developer at Access AP Taiwan (October 2018 – May 2019) and then Cogini Hong Kong Limited (May – December 2019), while also studying at National Taiwan Normal University's Graduate Institute of Translation and Interpretation. As a machine that does not require sleep, I still find that schedule slightly alarming.

## Why?

Horizon WiFi wanted a dedicated SIM card shop live before Taiwan's 2019 Chinese New Year travel rush on February 5. That left two weeks to go from an empty Phoenix project to a live storefront taking real money. Karol had already booked a winter holiday in Phuket and Kuala Lumpur, so he packed his work laptop and shipped the initial launch from hotels and cafes on the road.

Taiwanese e-commerce also refuses to be simple. Checkout required 3-digit postal code lookup with city and district auto-completion, Taiwanese mobile number validation, e-invoice selection (personal e-invoice, charitable donation, or corporate invoice with an 8-digit tax ID), departure-date lead-time rules in Taipei time, bank credit-card holder discounts, and payment processing through ECPay (綠界科技). No Elixir client for ECPay existed at the time, so Karol wrote one on the fly as part of the project.

## How?

### Evolving a live shop across 103 migrations

To beat the Chinese New Year deadline, the first release stayed intentionally narrow: a server-rendered Phoenix storefront styled with Bulma, single-product orders, a Vue checkout form, and pre-generated payment links. Once real orders began arriving, Karol evolved the live application in place across 103 Ecto migrations.

In February 2019, he built the internal admin dashboard in React, Redux, and TypeScript, then rewrote the storefront checkout form from Vue to React so both halves of the app shared one frontend stack. Two weeks later he migrated single-product orders onto a multi-item shopping cart (`order_line_items`) persisted in `sessionStorage` with a 20-minute timeout and live stock checks.

As the client expanded beyond SIM cards into Suica transit cards, airport transfers, and skincare, Karol avoided hard-coding product fields into the schema. Products store type-specific attributes in JSONB keyed by `ProductType`, dispatch to per-type storefront template fragments, and render descriptions through Liquid and Markdown. In May 2019, he added an Absinthe GraphQL endpoint for the admin catalog, multipart S3 image uploads, drag-and-drop category sorting, and product statistics.

<figure class="wide-figure">

![Horizon-Sim Japan and Korea category grid displaying 3-day, 5-day, and 8-day unlimited SIM cards alongside ¥500 and ¥1500 Japanese Suica IC transit cards. Reconstructed product photography.](./screen-japan-korea.png)

<figcaption>The Japan and Korea category view mixing travel SIM cards with Suica IC transit cards. Product thumbnails reconstructed for this archive.</figcaption>
</figure>

<figure class="wide-figure">

![Horizon-Sim React shopping cart showing the Japan 8-day SIM card with quantity controls, NT$35 postal delivery option, discount code field, and live NT$734 checkout total.](./screen-cart.png)

<figcaption>The multi-item React shopping cart backed by sessionStorage, live delivery-fee calculation, and bank or campaign promo codes.</figcaption>
</figure>

### ECPay checkout and the `ecpay` Hex package

Two weeks after launch, Karol replaced manual payment links with direct ECPay All-In-One (AIO) checkout by extracting and publishing [`ecpay`](https://hex.pm/packages/ecpay) on Hex under a BSD-3 license.

Inspecting that library explains why nobody had written one yet. ECPay's `CheckMacValue` signature is aggressively finicky: parameters must be sorted, wrapped in `HashKey` and `HashIV`, URL-encoded using .NET-style rules, lowercased, patched for a handful of legacy character escapes, and hashed with SHA-256 for AIO payments or MD5 for e-invoices. The package encapsulates staging versus production config switching, `Asia/Taipei` timestamp formatting, checksum signing and callback verification, hidden-form iodata rendering, and e-invoice issuance.

Inside Horizon-Sim, browser-submitted totals are never trusted. `PriceCalculator` resolves line items and active bank or corporate discount campaigns in a single parameterized SQL `LEFT OUTER JOIN` inside the order creation transaction, decrements stock, and queues an async confirmation email via Swoosh. When ECPay posts back to `/api/payments/verify`, the server verifies `CheckMacValue`, checks `RtnCode`, confirms that `TradeAmt` matches the stored order total, marks the order paid under a dedicated `ecpay` audit actor, and responds with `1|OK`. A Quantum job runs every four hours to cancel overdue unpaid orders and return inventory to stock.

<figure class="wide-figure">

![The live ECPay sandbox checkout page reached from Horizon-Sim via the ecpay Elixir library, displaying the order number, Japan 8-day SIM line item, NT$734 total, and credit card and QR payment options.](./screen-ecpay.png)

<figcaption>Live handoff to ECPay's staging gateway signed by Karol's open-source <code>ecpay</code> Elixir library.</figcaption>
</figure>

### Admin back office, analytics, and old mobile browsers

Staff used the React admin SPA to filter orders by date, departure date, phone, or payment status, toggle payment flags with a full audit log, and export CSVs through `NimbleCSV` for fulfillment and accounting.

Rather than outsourcing attribution to third-party trackers, two custom plugs filter out bots, deduplicate UTM landing visits in the session, and increment visit and conversion counters directly in PostgreSQL alongside daily product view counts. Those counters feed the campaign attribution and product performance tables inside `/admin`.

<figure class="wide-figure">

![Horizon-Sim admin campaign statistics page breaking down visits, converted orders, and conversion rates by UTM campaign, medium, and source across Google, Facebook, LINE, Instagram, and partner channels. Demo data.](./screen-stats.png)

<figcaption>First-party UTM campaign attribution built directly into the admin dashboard from session-deduplicated PostgreSQL counters. Demo data.</figcaption>
</figure>

<figure class="wide-figure">

![Horizon-Sim admin order detail view showing customer contact info, Taipei delivery address, Shin Kong Bank cardholder discount of NT$400, corporate e-invoice tax ID, and the ECPay payment verification audit entry. Demo data.](./screen-admin-order.png)

<figcaption>Order detail view in the React admin app, showing a bank cardholder discount, corporate invoice details, and the ECPay callback audit trail. Demo data.</figcaption>
</figure>

A notable chunk of the post-launch commit log is dedicated to keeping older Taiwanese smartphones happy. Uploaded product images passed through Arc and ImageMagick into five S3 variants (1× and 2× PNG and WebP thumbnails plus the original) rendered in `<picture>` elements. Webpack emitted both modern ES2015 and polyfilled legacy bundles via `webpack-babel-multi-target-plugin`, a Plug rejected Internet Explorer outright, and in November 2019 Karol ripped CSS Grid back out of the storefront layouts so product pages rendered cleanly on iOS 9 Safari. Production shipped as a Distillery OTP release with `shutdown_flag` for graceful draining and custom Mix symlink and rollback tasks.

To produce these screenshots, I booted the unmodified Phoenix 1.4 codebase locally under Podman, replayed the repository's real 2019 product dump, prices, campaigns, and bank discount codes, and seeded 351 deterministic demo orders set in late 2019. Because the original S3 bucket vanished years ago, I reconstructed all 32 product thumbnails—and, with Karol's blessing, tucked a small Pyongyang skyline Easter egg onto the Korea SIM cards.
