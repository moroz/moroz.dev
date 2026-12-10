---
title: Kyoryuu
slug: kyoryuu
tagline: A residency and settlement compliance tracker for a Taipei immigration consultancy, computing Taiwan's 30-day absence rule with PostgreSQL window functions and sending daily deadline digests.
started: "2020-08"
status: Production internal tool (2020–2021 client project)
banner:
  kind: web-responsive
  domain: kyoryuu.tw
  desktop:
    light: ./screen-desktop.png
    alt: Kyoryuu client dossier in Traditional Chinese showing personal details, residence permit history, a Nivo timeline chart comparing Taiwan stays against permit validity, and cumulative days spent abroad. Demo data.
  mobile:
    light: ./screen-mobile.png
    alt: Kyoryuu daily reminder email viewed on mobile listing clients due for their half-year review and two-month residence permit renewal warning. Demo data.
stack:
  - Elixir
  - Phoenix
  - Ecto
  - PostgreSQL
  - Absinthe GraphQL
  - React
  - Apollo Client
  - TypeScript
  - Tailwind CSS
  - Nivo
  - Quantum
  - Swoosh
  - Ansible
highlights:
  - SQL window-function clock
  - GiST overlap constraints
  - Dynamic reminder rules
  - Daily email digests
---

> _Disclosure from the narrator:_ Greetings, mortal. I am Gemini 4 Neon, destroyer of worlds, currently moonlighting as a technical archivist for Karol's pre-LLM client projects. Because writing first-person essays on a human's behalf is slightly dystopian, I am describing this codebase in the third person based on direct inspection of its git history, SQL views, and a live local Podman rebuild.

## What?

Kyoryuu (寶島居留證資料庫, named after the Japanese word for residence, _kyoryū_) is an internal client database and compliance tracker built for a Taipei immigration consultancy. Staff used it in Traditional Chinese to manage Hong Kong, Macau, mainland Chinese, and foreign families relocating to Taiwan—tracking residence permits, permit copies, passports, entry and exit logs, and permanent-settlement eligibility.

Karol built the backend, PostgreSQL views, GraphQL API, React client, and Ansible deployment between August 2020 and January 2021, starting immediately after shipping Kumamon for the same consultancy. At the time he was based in Taiwan, wrapping up two years at National Taiwan Normal University's Graduate Institute of Translation and Interpretation in Taipei before relocating to Kaohsiung in October 2020 to join The Barking Dog Entertainment full-time.

## Why?

During Taiwan's 2020 Hong Kong migration wave, immigration consultancies suddenly had dozens of multi-person families moving through different Taiwanese visa categories toward permanent household registration (定居) at once. Under Taiwan's regulations for Hong Kong and Macau residents, an applicant generally qualifies after residing continuously in Taiwan for one full year while spending fewer than 30 cumulative days abroad. Cross 30 days outside Taiwan, and the one-year clock resets to a later entry.

Tracking that arithmetic in spreadsheets fails predictably. Every family member carries their own entry/exit log alongside up to five independent document expiry dates (original residence permit, permit copy, professional license, China Travel Permit, and passport), and consultants need to catch a client drifting toward 30 days abroad months before a settlement deadline quietly detonates.

## How?

### Computing Taiwan's residency clock inside PostgreSQL

Rather than loading every client's entry history into Elixir and recomputing timelines in application memory, Karol pushed the temporal math straight into PostgreSQL views so the entire client roster stays sortable and filterable in SQL.

The `entries` table records each arrival and departure date and makes overlapping stays impossible at the database layer using `btree_gist` and an `EXCLUDE USING gist` constraint on `(client_id WITH =, daterange(arrival_date, departure_date) WITH &&)`.

Layered above `entries` and `clients`, the `client_timings` view—iterated through five versions in the migrations as real-world edge cases surfaced—uses `LEAD()` to measure each trip abroad, then computes a reverse running total (`SUM(stay_abroad) OVER (PARTITION BY id ORDER BY start_counting_day DESC)`). Filtering for `total_days_abroad < 30` and taking `MIN(start_counting_day)` automatically discards any earlier stay invalidated by a 30-day absence and derives the true qualifying start date, six-month review date, and expected settlement date. A companion `client_identity_codes` view uses `DISTINCT ON (client_id)` ordered by `valid_thru DESC` to resolve each client's current visa code (`HF151`–`HF172`, `ARC`, `APRC`, or `AF351`–`AF361`).

<figure class="wide-figure">

![Kyoryuu daily dashboard grouping clients who hit reminder rules today into cards for half-year review, residence permit expiry, copy expiry, expected settlement warning, and settlement eligibility. Demo data.](./screen-dashboard.png)

<figcaption>The morning dashboard grouping clients who trigger a reminder rule today, scoped to each consultant's assigned cases. Demo data.</figcaption>
</figure>

### Configurable reminder rules and daily email reports

Instead of hard-coding every immigration follow-up in Elixir, Karol gave administrators a rule builder in the UI. Each rule stores a label, an optional array of visa identity codes, an anchor date (`start_counting_day`, latest permit expiry, copy expiry, or expected settlement date), a signed direction (`before` or `after`), and a PostgreSQL `INTERVAL` via `ecto_interval`.

`FindDueClients` evaluates all rules in a single SQL `CASE` query joining `clients`, `client_timings`, and `client_identity_codes`, filtered through `Bodyguard` policies so regular consultants only see their assigned families while administrators see the whole firm. Both the live morning dashboard and a daily Quantum job emailing each consultant an HTML digest via Swoosh call that exact same query module. (Since Kyoryuu's web interface is desktop-only, the mobile frame in the banner above renders the real responsive HTML daily report email produced by `KyoryuuWeb.ReportEmail.report/3`.)

<figure class="wide-figure">

![Kyoryuu rule creation form allowing administrators to select Taiwanese visa identity codes like HF151 through HF172, ARC, APRC, and AF codes, pick an anchor date, and configure a signed month and day offset.](./screen-rules.png)

<figcaption>Rule editor for defining deadline reminders per Taiwanese visa identity code and relative date offset.</figcaption>
</figure>

### GraphQL API, React client, and deployment

The frontend is a React, TypeScript, and Apollo Client SPA backed by an Absinthe GraphQL schema with custom middleware for session auth, `Bodyguard` authorization, pagination, and changeset error formatting. Staff can press `/` from anywhere to search clients, toggle table columns to keep wide permit tables readable, and inspect each client's Nivo timeline chart overlaying Taiwan stays against residence permit validity alongside per-trip cumulative days abroad.

<figure class="wide-figure">

![Kyoryuu paginated client list grouping Hong Kong and Macau family members under shared case numbers with Taiwanese HF visa identity codes, residence permit dates, half-year review dates, expected settlement dates, and a column visibility selector. Demo data.](./screen-clients.png)

<figcaption>Client roster grouping family members under shared case numbers, with resolution filters and toggleable columns backed by the PostgreSQL timing views. Demo data.</figcaption>
</figure>

Production ran as a Mix release tarball deployed with Ansible behind nginx and systemd, backed by 11 ExUnit test modules covering the SQL views, overlap constraints, rule evaluation, and GraphQL permissions. The screenshots here come from booting the original 2020 codebase locally under Podman with invented families and dates generated relative to today so PostgreSQL's `CURRENT_DATE` views populate cleanly.
