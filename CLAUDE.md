# moroz.dev

Karol Moroz's website: Astro 6, Svelte 5, Tailwind 4, deployed by Netlify (deploy previews
on pull requests). Main font IBM Plex Sans (`@fontsource-variable/ibm-plex-sans`), monospace
IBM Plex Mono (`@fontsource/ibm-plex-mono`); fallback stacks in `src/styles/global.css`.

## Portfolio (`content/projects/<slug>/index.md`)

- Frontmatter schema: `src/content.config.ts`. `started` is the month the project began,
  quoted `"YYYY-MM"`; the list is sorted newest first (`order` breaks ties). Set
  `draft: true` for works in progress (visible in dev, excluded from prod) or
  `hidden: true` to exclude an entry everywhere while keeping its files.
- Every project needs a `cover` thumbnail (`screens.png` next to the entry) with
  `coverAlt`; `icon` is optional. Thumbnails are real screenshots (Playwright, desktop
  1440×900 @2x plus phone 390×844 @3x) composed side by side on a `rgb(200,205,212)`
  background; apps use screens from their own screenshots (screenshot tests, write-up
  figures).
- The body has level-2 sections `## What?`, `## Why?`, `## How?` in that order
  (subsections as `###`). The project page fails the build otherwise (`checkSections` in
  `src/lib/projects.ts`).
- Voice and style: write like a human developer talking to another developer—first-person
  (`I`), American English with Oxford commas, matching the blog. One clear thought per
  sentence. Avoid both Opus's stiff British-academic voice (`carries`, `therefore`,
  `in the manner of`, passive bureaucracy) and modern LLM tech-blog tics: bold-lead
  bullet catalogs (`- **Feature:** ...`), parenthetical fact-stuffing, clipped
  pseudo-aphorisms (`Simulators lie.`), excessive em-dashes, and repeating the `stack:`
  pills verbatim inside prose.
- Be honest about authorship: never claim "I wrote" code that was built with coding
  agents—credit Karol with the product design, architecture, threat model, review, and
  shipping.
- Don't name employers; Karol's day job is "Day Job Inc.".
- Links to codeshare-writeup PDFs point at a specific release's assets
  (`releases/download/<tag>/<file>`), never `latest/download`.
