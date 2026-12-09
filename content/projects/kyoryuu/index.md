---
title: Kyoryuu
slug: kyoryuu
tagline: A residency and settlement compliance tracker for a Taipei immigration consultancy, computing Taiwan's 30-day absence rule with PostgreSQL window functions and sending daily deadline digests.
started: "2020-08"
role: Lead full-stack developer, database design, deployment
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

## What?

Kyoryuu (寶島居留證資料庫, named after the Japanese word for residence, _kyoryū_) is an internal client database and deadline tracker for a Taipei immigration consultancy. Consultants used it in Traditional Chinese to manage Hong Kong, Macau, mainland Chinese, and foreign families relocating to Taiwan, tracking residence permits, permit copies, passports, entry and exit logs, and permanent-settlement eligibility.

I built the backend, database views, GraphQL API, React client, and Ansible deployment from August 2020 through January 2021, right after shipping a TECO Hong Kong booking tool for the same firm.

## Why?

During Taiwan's 2020 Hong Kong migration wave, immigration consultancies suddenly had dozens of multi-person families on different visa categories moving toward permanent settlement (定居) at the same time. Under Taiwan's regulations for Hong Kong and Macau residents, an applicant typically qualifies after staying in Taiwan continuously for one year while spending fewer than 30 days abroad in total. If someone racks up 30 or more days outside Taiwan, the one-year clock resets to a later entry.

Keeping track of that in spreadsheets breaks down fast. Every family member has their own entry/exit history and up to five independent document expiry dates (original residence permit, permit copy, professional license, China Travel Permit, and passport), and consultants need to catch a client approaching 30 days abroad months before the deadline slips.

## How?

### Computing Taiwan's residency clock inside PostgreSQL

Instead of pulling every client's entry history into Elixir and recomputing dates in memory, I pushed the temporal math into PostgreSQL views so the entire client table stays sortable and queryable in SQL.

The `entries` table stores each arrival and departure date and guards against overlapping trips at the database layer using `btree_gist` and an `EXCLUDE USING gist` constraint on `(client_id WITH =, daterange(arrival_date, departure_date) WITH &&)`.

On top of `entries` and `clients`, the `client_timings` view (refined through five versions as real edge cases came up) uses `LEAD()` to measure each trip abroad, then runs a reverse cumulative sum (`SUM(stay_abroad) OVER (PARTITION BY id ORDER BY start_counting_day DESC)`). Filtering for `total_days_abroad < 30` and taking `MIN(start_counting_day)` automatically drops any earlier stay invalidated by a 30-day absence and derives the true counting start date, the six-month review date, and the expected settlement date. A companion `client_identity_codes` view uses `DISTINCT ON (client_id)` ordered by `valid_thru DESC` to resolve each client's current permit code (`HF151`–`HF172`, `ARC`, `APRC`, or `AF351`–`AF361`).

<figure class="wide-figure">

![Kyoryuu daily dashboard grouping clients who hit reminder rules today into cards for half-year review, residence permit expiry, copy expiry, expected settlement warning, and settlement eligibility. Demo data.](./screen-dashboard.png)

<figcaption>The morning dashboard grouping clients who trigger a reminder rule today, scoped to each consultant's assigned cases. Demo data.</figcaption>
</figure>

### Configurable reminder rules and daily email reports

Rather than hard-coding every immigration follow-up into Elixir, admins configure rules directly in the UI. Each rule stores a label, an optional array of visa identity codes, an anchor date (`start_counting_day`, latest permit expiry, copy expiry, or expected settlement date), a signed direction (`before` or `after`), and a PostgreSQL `INTERVAL` via `ecto_interval`.

`FindDueClients` evaluates all rules in a single SQL `CASE` query against `client_timings` and `client_identity_codes`, filtered through `Bodyguard` permissions so regular consultants only see their assigned families while administrators see the whole firm. That same query powers both the live morning dashboard and a Quantum job that emails each consultant an HTML digest every morning via Swoosh.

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

Production ran as a Mix release tarball deployed with Ansible behind nginx and systemd, covered by 11 ExUnit test modules for the SQL views, overlap constraints, rule matching, and GraphQL permissions. The screenshots here come from booting the original 2020 codebase locally under Podman with invented families and dates generated relative to today so the `CURRENT_DATE` views populate cleanly.
