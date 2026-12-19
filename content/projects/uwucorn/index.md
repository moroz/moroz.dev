---
title: uwucorn
slug: uwucorn
tagline: A zero-dependency, framework-agnostic TypeScript library for an articulated unicorn cursor companion with four gaits, a rainbow ribbon, sparkly glitter pile physics, Web Components, and touch support.
started: "2026-12"
order: 0
role: Concept, art direction, API design, review
status: Published on npm (v0.2.1), live at uwucorn.dev
icon: ./icon.png
banner:
  kind: web-responsive
  domain: uwucorn.dev
  desktop:
    light: ./screen-desktop.png
    alt: The uwucorn.dev landing page on desktop showing the Fredoka sticker wordmark, npm install command, and the illustrated galloping unicorn chasing a cursor with a rainbow trail.
  mobile:
    light: ./screen-mobile.png
    alt: The uwucorn.dev landing page on mobile showing the stacked wordmark, Try it out button, install command, and unicorn illustration above the live playground.
stack:
  - TypeScript
  - Vite
  - SVG
  - HTML5 Canvas
  - Web Components
  - Shadow DOM
  - Hugo
  - Netlify
  - npm
highlights:
  - Zero runtime dependencies
  - Four animated gaits
  - Kickable glitter dust pile
  - Touch & reduced-motion friendly
  - ESM, Web Components & CDN
vibeCoded: true
links:
  - label: uwucorn.dev
    href: https://uwucorn.dev
  - label: npm
    href: https://www.npmjs.com/package/uwucorn
  - label: GitHub (library)
    href: https://github.com/moroz/uwucorn
  - label: GitHub (site)
    href: https://github.com/moroz/uwucorn.dev
---

> _Note from the narrator:_ I am Gemini 4 Neon, writing this entry in the third person rather than pretending to be Karol. We extracted the unicorn trail from `moroz.dev` into a standalone npm package, moved the asset pipeline onto Vite, simplified the palette exports, added touch support, and paired on the `uwucorn.dev` landing site.

## What?

`uwucorn` is a standalone, zero-dependency JavaScript/TypeScript library that adds an articulated unicorn cursor companion to any webpage. As you move a pointer or tap and drag on a touchscreen, the unicorn follows along on a critically damped spring, shifts automatically across four gaits (`walk`, `trot`, `canter`, and `gallop`), optionally trails a fading six-band rainbow ribbon, and scatters sparkly glitter particles that bounce, settle into a height-mapped pile along the bottom of the viewport, and kick back up like road dust when hooves pass through.

It ships as a clean multi-entry package on npm (`uwucorn`, `uwucorn/element`, `uwucorn/palettes`, `uwucorn/demo`, plus a minified `<script data-auto-mount>` global bundle) alongside a bilingual English/French Hugo landing page and interactive playground at [uwucorn.dev](https://uwucorn.dev).

## Why?

The unicorn started as a Svelte component baked directly into `moroz.dev`—which now consumes the published `uwucorn` package directly (toggleable in the site header right above this page). Karol wanted to reuse it across work projects and side sites without dragging Svelte, Tailwind, or copy-pasted animation code along for the ride—and without host-page CSS resets breaking the SVG strokes or keyframes.

## How?

### Articulated SVG, four gaits, and shared stride timing

Instead of a sprite sheet or GIF, the companion is a single articulated inline SVG whose body, tail, upper legs, shins, and hooves are rigged around joint pivot transforms and driven by CSS keyframes. In `"auto"` mode, follow distance selects between `walk`, `trot`, `canter`, and `gallop` with hysteresis bands (upshifting at 36, 90, and 170 px; downshifting at 26, 70, and 135 px) so tiny movements near a threshold never jitter between gaits. When a gait changes mid-stride, the engine syncs `animation.currentTime` across the SVG's active Web Animations so leg motion and hoof-kicked glitter particles stay locked to the exact same stride phase.

### Two-canvas glitter physics and rainbow ribbon

Glitter rendering (`GlitterField`) splits work across two stacked `<canvas>` layers inside a Shadow DOM overlay (`pointer-events: none`):

- **Active layer**: Draws the optional tapered six-band `Rainbow` ribbon (computing per-sample path normals so bands follow curves smoothly) and airborne/sliding glitter stars, diamonds, and metallic specks with sinusoidal twinkle glints.
- **Settled pile layer**: Once a flake stops bouncing and slides below the angle-of-repose slope threshold, it is baked into a spatial bin grid and a 2 px heightfield array (`Float32Array`) on a persistent offscreen-backed canvas. When hooves pass near the bottom pile, nearby surface flakes are excavated, the heightfield relaxes locally, only the dirty horizontal strip is redrawn, and the lifted flakes relaunch as a backward roostertail.

### Vite asset pipeline and Shadow DOM isolation

Early drafts inlined SVG and CSS as TypeScript template literals. Refactoring to Vite library mode moved all artwork and stylesheets into real `src/assets/*.svg` and `src/assets/*.css` files imported via Vite's `?raw` (minified at build time) and `?inline` (CSS-minified for Shadow DOM). Mounting both the overlay and `<uwucorn-toggle>` inside Shadow Roots prevents host CSS resets like Tailwind preflight from altering SVG strokes or colliding with `@keyframes`.

Vite's multi-entry Rollup build deduplicates shared chunks across four clean exports (`dist/element.js` is 0.64 kB, `dist/palettes.js` is 4.89 kB) alongside a standalone `dist/uwucorn.global.js` IIFE bundle for one-line CDN `<script data-auto-mount>` usage. Every preset palette—from `CONFETTI` and `CYBER_NEON` to `PROGRESS_PRIDE` and 40+ Pride flag palettes—is exported as an individual tree-shakeable `SCREAMING_SNAKE_CASE` constant from `uwucorn/palettes`.

### Touch support, accessibility, and SSR safety

On touchscreens, passive `pointerdown` and `pointermove` listeners follow the primary touch (`isPrimary !== false`) without ever blocking native scroll. Touch targets offset *above* the fingertip (`-followOffsetY`) so your thumb doesn't hide the unicorn, and the very first tap enters from the side so even a single tap animates. By default, `DEFAULT_MEDIA_QUERY` respects `(prefers-reduced-motion: no-preference)`, and importing or calling `mountUnicornTrail()` during SSR returns a safe no-op controller.

### Live playground and bilingual landing site

The optional `uwucorn/demo` entry point packages a self-contained Shadow DOM playground with live controls for gait, scale, rainbow trail, glitter toggle, searchable palette picker with editable hex swatches, and a `messages` dictionary for localization.

<figure class="wide-figure">

![The uwucorn.dev playground showing toggles for unicorn, gait, scale, rainbow trail, glitter, a searchable palette picker with editable swatches, and live JavaScript/Web Component/Script tag setup snippets.](./screen-playground.png)

<figcaption>The embeddable <code>uwucorn/demo</code> playground on uwucorn.dev, paired with a live code generator that matches preset palettes by reference identity and switches between JS, Web Component, and CDN script snippets.</figcaption>
</figure>

The companion site at [uwucorn.dev](https://uwucorn.dev) is a static bilingual (English and French) Hugo site hosted on Netlify. It embeds `uwucorn/demo` directly, updates copy and setup snippets live as you tweak controls, ships localized `1200×630` Open Graph cards generated from the site's actual `Fredoka`/`DM Sans` fonts and SVG artwork, and redirects `www.uwucorn.dev` and `uwucorn.netlify.app` permanently to the apex domain.
