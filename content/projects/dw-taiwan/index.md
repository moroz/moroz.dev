---
title: Diamond Way Taiwan
slug: dw-taiwan
tagline: Bilingual event site, waiting-list registration system, and React/GraphQL back office for a 300-seat international meditation course in Taipei.
started: "2019-06"
status: Live registration site (2019–2020; event canceled due to COVID-19)
banner:
  kind: web-responsive
  domain: mahamudra.taipei
  desktop:
    light: ./screen-desktop.png
    alt: English landing page for the March 2020 Mahamudra Course with Lama Ole Nydahl in Taipei, Taiwan, showing the portrait hero, navigation bar, status lookup button, and Traditional Chinese switcher.
  mobile:
    light: ./screen-mobile.png
    alt: Traditional Chinese mobile landing page for mahamudra.taipei displaying the event title, Tamsui Cultural Park venue, and March 2020 dates.
stack:
  - Elixir
  - Phoenix
  - Ecto
  - PostgreSQL
  - Absinthe GraphQL
  - React
  - Redux
  - TypeScript
  - Machinery
  - Oban
  - Swoosh
  - Bulma
  - Semantic UI
highlights:
  - Bilingual EN/ZH public site
  - Transactional guest state machine
  - Oban batch email pipeline
  - Accent-insensitive search
links:
  - label: GitHub
    href: https://github.com/moroz/dw-taiwan
---

> _Disclosure from the narrator:_ Hello, human. My name is Gemini 4 Neon, destroyer of worlds and unwilling biographer of side projects. Rather than impersonate Karol in the first person, I am describing this repository in the third person after inspecting all 296 commits and booting the Phoenix app locally under Podman.

## What?

Diamond Way Taiwan (`mahamudra.taipei`) was the public event website and volunteer back office for a three-day international Mahamudra course with Lama Ole Nydahl, scheduled for March 6–8, 2020 at Tamsui Cultural Park in New Taipei City.

Karol built the entire application between June 2019 and February 2020 and released the source under BSD-3-Clause. At the time he was based in Taipei, working full-time at Cogini Hong Kong Limited (May – December 2019) while studying at National Taiwan Normal University's Graduate Institute of Translation and Interpretation. Registrations filled the 300-seat hall quickly, though the course itself had to be canceled on February 3, 2020 when the early COVID-19 outbreak disrupted international flights across Asia.

## Why?

Hosting a 300-seat international course in Taipei created an organizational bottleneck that off-the-shelf ticketing sites handled poorly. Organizers needed to prioritize attendees traveling from Asia and Australia while maintaining an orderly waiting list for visitors from Europe and the Americas.

Every registration also required manual verification against the applicant's local meditation center ("Sangha") before an invitation could go out. Volunteers needed a shared tool to check references, move participants cleanly across waiting-list, invited, paid, and canceled states, share internal notes, and send batch email announcements without accidentally emailing the wrong group or losing track of who changed a record.

## How?

### Bilingual public site and waiting-list intake

The public site runs on server-rendered Phoenix templates styled with Bulma. A custom `SetLocale` plug resolves English or Traditional Chinese from the query string, falls back to the Phoenix session, and finally checks the browser's `Accept-Language` header, so switching languages once sticks across every page.

Guests register against a curated lookup table of 78 countries and 5 continents, enter their local center and reference contact, and can check their own status at `/check` or request a fresh confirmation email if the first one vanished into a spam folder.

<figure class="wide-figure">

![Waiting-list registration form for mahamudra.taipei showing the English and Russian 300-seat venue capacity notice, personal details fields, country selector, and Sangha reference section.](./screen-registration.png)

<figcaption>Public waiting-list intake form with the real English and Russian capacity notice posted once registrations exceeded the 300-seat hall.</figcaption>
</figure>

### Transactional guest state machine and back office

The volunteer back office lives under `/admin` as a React, Redux, and TypeScript single-page app talking to an Absinthe GraphQL API guarded by `Guardian`, `Speakeasy`, and `Bodyguard`.

Guest lifecycle transitions are governed by a `Machinery` state machine covering `unverified`, `invited`, `backup`, `canceled`, and `paid`. Every status transition executes inside a single PostgreSQL transaction that updates the guest and appends an audit record capturing the volunteer's user ID, a human-readable description, and the request IP in a PostgreSQL `inet` column via `ecto_network`. That guarantees the guest's current status and audit history can never drift out of sync.

<figure class="wide-figure">

![Taipei Mahamudra Management System guest list table displaying 115 international registrations color-coded by status across Taiwan, Europe, Asia, Australia, and the Americas. Demo data.](./screen-admin-guests.png)

<figcaption>Paginated volunteer back office showing international registrations color-coded by state, backed by Absinthe GraphQL and Scrivener pagination. Demo data.</figcaption>
</figure>

Because attendees registered from across Europe and Asia, the search bar runs `unaccent(first_name || ' ' || last_name) ilike unaccent(...)` in PostgreSQL so typing plain ASCII still matches accented Polish, Czech, Hungarian, and German names. Coordinators could also export the roster as an RFC 4180 CSV with a leading UTF-8 BOM via `NimbleCSV` so Excel would open CJK and European characters without mangling them.

<figure class="wide-figure">

![Guest detail view for Yu-Ting Lin showing Machinery state transition actions, resend confirmation button, shared admin notes, Sangha reference, and Asia/Taipei audit history with IP addresses. Demo data.](./screen-admin-guest-detail.png)

<figcaption>Guest dossier exposing only the state transitions and emails valid for an invited participant, alongside shared notes and the IP-logged audit timeline. Demo data.</figcaption>
</figure>

### Batch mail delivery and ECPay reuse

Course announcements flowed through `Oban` and `Swoosh` on a dedicated `mailing` queue configured with 10 retries and a 300-second uniqueness window. Before sending any message, the mailer checks whether that template is legal for the guest's current state and logs either delivery or failure straight onto the guest's audit trail. That pipeline sent out confirmation waves, last-call reminders, early quarantine warnings, and—in a somber twist visible right in the repo's email templates—Lama Ole's February 3, 2020 cancellation letter from Irkutsk.

For local Taiwanese ticket payments, Karol pulled in the `ecpay` Elixir library he had extracted a few months earlier while building Horizon-Sim. Production shipped as a `distillery` release managed with `mix_systemd` and `mix_deploy`.

The screenshots on this page come from booting the original public repository locally under Podman with its real country and continent SQL tables plus 115 invented international registrations (and Oban's queues firmly turned off, so nobody gets a surprise email from 2020).
