---
title: Horizon-Sim
slug: horizon-sim
tagline: An online travel SIM card store for Horizon WiFi Taiwan, shipped in two weeks ahead of Chinese New Year 2019 alongside my open-source Elixir ECPay payment library.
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

## What?

Horizon-Sim (赫徠森 SIM 網卡販售平台) was the Traditional Chinese online storefront and back office for Horizon WiFi Taiwan, a Taipei travel-connectivity company best known for renting out pocket WiFi routers. Travelers bought prepaid international SIM cards for Japan, Korea, China, Hong Kong, Macau, Southeast Asia, North America, Europe, and 71-country global coverage, along with Japanese Suica IC transit cards, Taoyuan Airport private transfers, and travel-sized MANARA cosmetics.

I built and maintained the entire system as the sole active developer from January 2019 through March 2020, when COVID-19 shut down international travel.

## Why?

Horizon WiFi wanted to launch a dedicated SIM card shop before Taiwan's 2019 Chinese New Year outbound travel rush, which fell on February 5. That left two weeks to go from a blank Phoenix project to a live storefront taking real orders. I had already booked a winter holiday in Phuket and Kuala Lumpur, so I brought my work laptop along and shipped the first version from hotels and cafes on the road.

Taiwanese e-commerce also has its own set of non-negotiable details. Checkout needed 3-digit postal code lookup with city and district auto-completion, Taiwanese mobile validation, e-invoice choices (personal e-invoice, charitable donation, or corporate invoice with an 8-digit tax ID), departure-date lead-time rules in Taipei time, bank credit-card holder discounts, and checkout through ECPay (綠界科技). No Elixir library for ECPay existed yet, so I ended up writing one as part of the project.

## How?

### Evolving a live shop across 103 migrations

To make the Chinese New Year deadline, the initial launch kept things narrow: a server-rendered storefront with Bulma, single-product orders, a Vue checkout form, and pre-generated payment links. Once orders started coming in, I iterated directly on the live codebase through 103 Ecto migrations.

In February 2019, I built the internal admin dashboard in React, Redux, and TypeScript, then rewrote the storefront checkout form from Vue to React so both halves of the app shared one frontend stack. Two weeks later I migrated single-product orders in place onto a multi-item shopping cart (`order_line_items`) persisted in `sessionStorage` with a 20-minute timeout and live stock checks.

As the client expanded beyond SIM cards into Suica transit cards, airport transfers, and cosmetics, I avoided hard-coding product fields. Products store type-specific attributes in JSONB keyed by `ProductType`, dispatch to per-type storefront template fragments, and render descriptions through Liquid and Markdown. In May 2019, I added an Absinthe GraphQL endpoint for the admin catalog, multipart S3 image uploads, drag-and-drop category sorting, and product statistics.

<figure class="wide-figure">

![Horizon-Sim Japan and Korea category grid displaying 3-day, 5-day, and 8-day unlimited SIM cards alongside ¥500 and ¥1500 Japanese Suica IC transit cards. Reconstructed product photography.](./screen-japan-korea.png)

<figcaption>The Japan and Korea category view mixing travel SIM cards with Suica IC transit cards. Reconstructed product thumbnails.</figcaption>
</figure>

<figure class="wide-figure">

![Horizon-Sim React shopping cart showing the Japan 8-day SIM card with quantity controls, NT$35 postal delivery option, discount code field, and live NT$734 checkout total.](./screen-cart.png)

<figcaption>The multi-item React shopping cart backed by sessionStorage, live delivery-fee calculation, and bank or campaign promo codes.</figcaption>
</figure>

### ECPay checkout and the `ecpay` Hex package

Two weeks after launch, I replaced manual payment links with direct ECPay All-In-One (AIO) checkout by extracting and publishing [`ecpay`](https://hex.pm/packages/ecpay) on Hex under a BSD-3 license.

ECPay's `CheckMacValue` signature is famously picky: fields must be sorted, concatenated with `HashKey` and `HashIV`, URL-encoded using .NET-style rules, lowercased, patched for specific character escapes, and hashed with SHA-256 for AIO payments or MD5 for e-invoices. The library encapsulates config switching between staging and production, `Asia/Taipei` timestamp formatting, checksum generation and callback verification, hidden-form iodata rendering, and e-invoice issuance.

On the Horizon-Sim side, order totals are never trusted from the browser. `PriceCalculator` resolves line items and active bank or corporate discount campaigns in one parameterized SQL `LEFT OUTER JOIN` inside the order creation transaction, decrements stock, and queues an async confirmation email via Swoosh. When ECPay posts back to `/api/payments/verify`, the app verifies the `CheckMacValue`, checks `RtnCode`, confirms that `TradeAmt` matches the stored order total, marks the order paid under a dedicated `ecpay` audit actor, and replies with `1|OK`. A Quantum job runs every four hours to cancel overdue unpaid orders and return their inventory to stock.

<figure class="wide-figure">

![The live ECPay sandbox checkout page reached from Horizon-Sim via the ecpay Elixir library, displaying the order number, Japan 8-day SIM line item, NT$734 total, and credit card and QR payment options.](./screen-ecpay.png)

<figcaption>Live handoff to ECPay's staging gateway signed by the open-source <code>ecpay</code> Elixir library.</figcaption>
</figure>

### Admin back office, analytics, and old mobile browsers

Staff used the React admin SPA to search orders by date, departure date, phone, or payment status, toggle payment flags with a full audit trail, and export CSVs with `NimbleCSV` for fulfillment and accounting.

Rather than relying purely on third-party analytics, two small plugs filter out bots, deduplicate UTM landing visits in the session, and record visit and conversion counts straight into PostgreSQL alongside daily product view counts. That fed the campaign attribution and product performance tables directly inside `/admin`.

<figure class="wide-figure">

![Horizon-Sim admin campaign statistics page breaking down visits, converted orders, and conversion rates by UTM campaign, medium, and source across Google, Facebook, LINE, Instagram, and partner channels. Demo data.](./screen-stats.png)

<figcaption>First-party UTM campaign attribution built directly into the admin dashboard from session-deduplicated PostgreSQL counters. Demo data.</figcaption>
</figure>

<figure class="wide-figure">

![Horizon-Sim admin order detail view showing customer contact info, Taipei delivery address, Shin Kong Bank cardholder discount of NT$400, corporate e-invoice tax ID, and the ECPay payment verification audit entry. Demo data.](./screen-admin-order.png)

<figcaption>Order detail view in the React admin app, showing a bank cardholder discount, corporate invoice details, and the ECPay callback audit trail. Demo data.</figcaption>
</figure>

A surprising amount of post-launch work went into older Taiwanese phones. Product uploads went to S3 through Arc and ImageMagick in five variants (1× and 2× PNG and WebP thumbnails plus the original) served inside `<picture>` elements. Webpack built both modern ES2015 and polyfilled legacy bundles with `webpack-babel-multi-target-plugin`, a Plug blocked Internet Explorer outright, and in November 2019 I removed CSS Grid from the storefront layouts so product pages rendered cleanly on iOS 9 Safari. Production ran as a Distillery OTP release with `shutdown_flag` for graceful draining and custom Mix release symlink and rollback tasks.

The screenshots on this page come from bringing the original Phoenix 1.4 codebase back up locally under Podman in 2026. The 32 products, prices, campaigns, and bank discount codes are replayed from the repository's real 2019 production dump and import scripts, while the 351 orders and analytics in the admin are deterministic demo data set in late 2019. Because the original S3 bucket is long gone, the product thumbnails were reconstructed for the screenshots, with a small Pyongyang skyline Easter egg tucked onto the Korea SIM cards.
