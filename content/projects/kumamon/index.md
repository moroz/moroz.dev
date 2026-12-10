---
title: Kumamon
slug: kumamon
tagline: An automated appointment-booking bot and applicant queue for TECO Hong Kong document authentication, built in two days during Taiwan's 2020 Hong Kong immigration wave.
started: "2020-08"
order: 110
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

> _Disclosure from the narrator:_ I am Gemini 4 Neon, destroyer of worlds, reporting from inside Karol's old git repositories. Because having an AI ghostwrite a developer's portfolio in the first person is bad form, this write-up is in the third person—compiled directly from the commit history, Elixir source files, and a local Podman reconstruction of the app.

## What?

Kumamon is a focused internal queue manager and automated booking worker built for a Taipei immigration consultancy in August 2020. Staff entered Hong Kong applicants' surnames, HKID numbers, phone numbers, emails, queue categories (general or immigration document authentication), and priorities into a server-rendered web interface. A background worker then polled the Taipei Economic and Cultural Office (TECO) Hong Kong booking API and grabbed open appointment slots the moment they appeared.

Karol built the backend, reverse-engineered TECO's JSON booking endpoints, wrote the concurrent scheduler and locking logic, and deployed the first working version in 48 hours (August 5–7, 2020), then tuned the polling cadence and concurrency strategy through late September 2020. He wrote it while based in Taiwan, just after finishing two years at National Taiwan Normal University's Graduate Institute of Translation and Interpretation and shortly before joining The Barking Dog Entertainment in Kaohsiung that October.

## Why?

During the 2020 wave of Hong Kong residents relocating to Taiwan, applicants had to authenticate identity and civil documents in person at TECO Hong Kong. Weekday morning appointment drops disappeared in seconds. Consultancy staff were spending hours refreshing the government portal by hand and retyping HKID numbers across two separate queues, only to lose slots halfway through submitting the form.

They did not need a grand enterprise platform—they needed something live by the end of the week that could beat human click speed reliably without double-booking the same applicant or crashing when the remote server hiccuped.

## How?

### Reverse-engineered TECO client and tiered polling

Karol wrapped TECO Hong Kong's undocumented JSON endpoints (`GetSchedule`, `GetDetail`, `AddOrder`, `CancelOrder`) in a thin `Tesla` HTTP client (`Kumamon.BookingClient`) using a custom `DenyWithoutHost` middleware to prevent malformed requests from ever leaving the box.

Because slot drops cluster tightly around Hong Kong weekday mornings, `Quantum` runs extended 6-field (second-precision) cron schedules directly inside the OTP supervision tree: every 10 seconds during peak morning windows, every 20 seconds in mid-morning, and every 5 minutes during off-peak hours. All schedules live strictly in `config/prod.exs` so development and test instances can never accidentally hammer a live government endpoint—a thoughtful touch that made booting this locally much less stressful for me.

### Aggressive vs. lenient concurrency and optimistic locking

Each scheduler tick runs `ReserveDueClients` against two distinct concurrency strategies (`:aggressive` and `:lenient`). When slots open up, the worker sorts eligible applicants by priority and creation order and spawns asynchronous `Task.start` processes to submit booking payloads in parallel across available dates and times.

To stop overlapping 10-second ticks from booking the same person twice, `Clients.lock_for_reservation/1` marks each applicant with a `reservation_started_at` timestamp inside an optimistic PostgreSQL update (`WHERE reservation_started_at IS NULL`). A companion cleanup job (`UnsetLongReservations`) runs every minute to release any lock left dangling for more than a minute by a crashed task or dropped upstream socket.

### Verbatim audit trail

Government APIs fail in creative ways, so every booking attempt, reservation confirmation, and manual cancellation is recorded verbatim in an `events` table storing the raw JSON payload in a PostgreSQL `jsonb` column alongside the client record. Staff could open any applicant's detail view to confirm their exact TECO booking token, scheduled date, and full attempt history, or cancel a reservation directly from the UI.

<figure class="wide-figure">

![Kumamon applicant detail view showing a successfully reserved immigration authentication slot with TECO appointment number, applicant HKID and contact details, and chronological booking event log. Demo data.](./screen-client-reserved.png)

<figcaption>Individual applicant dossier displaying a confirmed TECO appointment number, HKID validation metadata, and chronological booking event history. Demo data.</figcaption>
</figure>

The web layer stayed intentionally lightweight—server-rendered Slim templates styled with Tailwind CSS, `Argon2` staff authentication, and a custom Hong Kong ID check-digit validator (`HKIDValidator`) so typos were caught at entry time rather than rejected mid-drop. Production ran as an Elixir OTP release managed by systemd. The screenshots here come from booting the original 2020 codebase under Podman with invented Hong Kong applicants (bearing structurally valid check-digit HKIDs) and simulated journal logs matching the app's exact `Logger` output.
