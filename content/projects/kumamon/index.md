---
title: Kumamon
slug: kumamon
tagline: An automated appointment-booking bot and applicant queue for TECO Hong Kong document authentication, built in two days during Taiwan's 2020 Hong Kong immigration wave.
started: "2020-08"
order: 110
role: Lead engineer, API integration, deployment
status: Production internal tool (2020 client project)
banner:
  kind: web-terminal
  domain: kumamon.tw
  command: journalctl -u kumamon -f
  dashboard:
    light: ./screen-dashboard.png
    alt: Kumamon applicant queue in Traditional Chinese showing Hong Kong applicants with HKIDs, phone numbers, immigration or general category, and color-coded booking statuses. Demo data.
  terminal:
    light: ./screen-terminal.png
    alt: Simulated systemd journal output showing Kumamon's Quantum worker checking available TECO Hong Kong slots and firing concurrent asynchronous reservation tasks.
stack:
  - Elixir
  - Phoenix
  - Ecto
  - PostgreSQL
  - Tesla
  - Quantum
  - Slim
  - Tailwind CSS
  - Argon2
  - systemd
highlights:
  - Shipped in 48 hours
  - Sub-minute Quantum polling
  - Concurrent Task workers
  - Optimistic DB locking
---

## What?

Kumamon is a small internal queue manager and automated booking worker built for a Taipei immigration consultancy in August 2020. Staff entered Hong Kong applicants' surnames, HKID numbers, phone numbers, emails, queue categories (general or immigration document authentication), and priorities into a server-rendered web interface. A background worker polled the Taipei Economic and Cultural Office (TECO) Hong Kong booking API and grabbed open appointment slots as soon as they appeared.

I built the backend, reverse-engineered TECO's JSON booking endpoints, wrote the concurrent scheduler and locking workflow, and deployed the first working version in two days (August 5–7, 2020). Shuhan Hu helped with the Slim and Tailwind layout, and I tuned the polling cadence and concurrency strategy through late September 2020.

## Why?

During the 2020 surge of Hong Kong residents relocating to Taiwan, applicants had to authenticate identity and civil documents in person at TECO Hong Kong. Weekday morning appointment drops sold out in seconds. Consultancy staff were spending hours refreshing the portal by hand and retyping HKID and contact details across two separate queues, only to lose slots mid-form.

Automating the booking loop freed staff to focus on case preparation and let the firm reliably reserve slots in priority order without double-booking clients.

## How?

### Reverse-engineered Tesla client and tiered Quantum polling

Inspecting TECO Hong Kong's web portal showed a straightforward JSON API for listing open dates, fetching time slots with remaining quotas, and submitting reservations via `PUT /createBooking`. I wrapped those endpoints behind a shared `Tesla` macro injecting JSON handling, referer and `Sec-Fetch-*` headers, and a configurable browser user-agent.

In production, `Quantum` ran on an extended six-field cron schedule tuned to TECO's weekday release window: polling every 12 seconds for immigration slots and every 15 seconds for general slots around the morning drop, then stepping down to every 10 to 12 minutes through the rest of the weekday to pick up cancellations. The scheduler lived only in `prod.exs` so development and test runs never touched the external API.

### Dual async strategies and optimistic database locking

When open slots appeared, `ReserveDueClients` pulled queued applicants ordered by `priority DESC, inserted_at ASC` and chose between two non-awaited `Task.start` strategies. If only a single slot opened with a given quota, an aggressive strategy dispatched concurrent booking tasks for the top N applicants at once. When several slots opened together, a lenient strategy shuffled the slots first so workers didn't all contend for the same first slot, then zipped applicants across them.

Because ticks fired every 12 seconds without waiting on in-flight HTTP calls, each task reloaded its applicant row and atomically transitioned `status` from `:new` to `:locked` with a `locked_at` timestamp before issuing the booking request. Slot-full rejections or HTTP errors unlocked the row immediately so the next tick could retry. A companion Quantum job ran every minute to unlock any row stuck in `:locked` for more than 60 seconds after a crash or hung connection.

<figure class="wide-figure">

![Kumamon applicant detail view for a successfully booked client showing category, UTC+8 appointment time, HKID, and the event log containing the raw JSON confirmation payload from TECO's API. Demo data.](./screen-client-reserved.png)

<figcaption>Applicant detail page recording a confirmed booking alongside the verbatim JSON payload stored in the event log. Demo data.</figcaption>
</figure>

### Audit log, hardening, and deployment

Every automated attempt and manual cancellation wrote a record to `events`, storing the verbatim JSON response from TECO in a JSONB column so consultants had immediate booking proof and I could diagnose API quirks from the browser. Accounts used Argon2 password hashing, a small `DenyWithoutHost` plug rejected raw IP scans, and the app ran as an Elixir Mix release managed by `systemd` serving HTTPS directly over Let's Encrypt.

The web screenshots here come from booting the original Phoenix 1.5 app locally under Podman with invented Hong Kong applicants (valid HKID check digits and realistic phone/email formats) and simulated booking events; the terminal overlay illustrates the exact log lines emitted by `ReserveDueClients` and `Reservation`.
