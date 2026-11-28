---
title: neter.ch
slug: neter-ch
tagline: Migrated a Swiss gynecology practice from Wix to a static Astro site, consolidating five legacy domains and moving all media onto a Pulumi-managed S3 and CloudFront CDN.
started: "2025-08"
role: Development, content migration, infrastructure
status: Live in production, co-maintained with the practice
cover: ./screens.png
coverAlt: The neter.ch homepage on desktop and mobile, showing navigation, the practice owner's portrait with quick links, and the online appointment booking button.
stack:
  - Astro
  - Svelte
  - Tailwind CSS
  - TypeScript
  - Netlify
  - Netlify Forms
  - Amazon S3
  - CloudFront
  - Pulumi (Go)
  - Python
highlights:
  - Wix migration
  - Five legacy domains consolidated
  - Pulumi-managed CDN
links:
  - label: neter.ch
    href: https://www.neter.ch
---

## What?

neter.ch is the website for Frauenarztpraxis am Graben, a gynecology and obstetrics practice with two locations in Aarau, Switzerland. It includes service pages, individual staff profiles and CVs, an online repeat-prescription form, appointment booking, patient leaflets, a photo gallery, and location maps.

## Why?

The practice's old website was stuck on Wix, spread across five legacy domains, and missing basic structured data for search engines. I rebuilt it as a Git-backed static site on infrastructure the practice controls, consolidated all five domains under `neter.ch`, and set up a Markdown and YAML content workflow that the practice staff can edit themselves.

## How?

### Static site and structured data

The site is a static Astro build with Svelte 5 components and Tailwind CSS, hosted on Netlify. Pages, services, and staff CVs live in Markdown, MDX, and YAML content collections. Repeat-prescription and contact forms are handled by Netlify Forms, booking embeds the OneDoc widget, and the map uses the Google Maps JavaScript API.

Every page outputs schema.org `MedicalClinic` structured data whose opening hours come from the same YAML file that renders them on the page, so search snippets stay in sync whenever hours change.

### Automated Wix migration

Instead of copying everything by hand, I used Python scripts to parse the old Wix pages (including the staff roster and portraits), download all images and PDFs from Wix's CDN, upload them to S3 under fresh UUID keys, and rewrite every asset link in the Markdown source. A link checker verifies external URLs across the site, and all five legacy domains (both apex and `www`) permanently redirect to `neter.ch`.

### Infrastructure

Images and patient PDFs are served from an S3 bucket behind CloudFront, defined with Pulumi in Go. UUID object keys make every upload immutable so updated files never get stuck behind stale CDN caches, and Pulumi deletion protection guards the bucket and distribution against accidental teardown.
