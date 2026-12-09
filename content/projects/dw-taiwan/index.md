---
title: Diamond Way Taiwan
slug: dw-taiwan
tagline: Bilingual event site, waiting-list registration system, and React/GraphQL back office for a 300-seat international meditation course in Taipei.
started: "2019-06"
role: Sole developer, designer, operator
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

## What?

Diamond Way Taiwan (`mahamudra.taipei`) was the public event site and volunteer back office for a three-day international Mahamudra course with Lama Ole Nydahl scheduled for March 6–8, 2020 at Tamsui Cultural Park in New Taipei City.

I built the entire application from June 2019 through February 2020 and released the source under BSD-3-Clause. Registration filled the 300-seat venue quickly, though the course itself had to be canceled on February 3, 2020 when the early COVID-19 outbreak disrupted flights across Asia.

## Why?

Hosting a small international course in Taipei created a coordination headache that generic event platforms did not fit. The venue could only hold 300 people, and organizers wanted to give priority to practitioners traveling from Asia and Australia while still keeping an orderly waiting list for visitors from Europe and the Americas.

Every registration also had to be verified against the applicant's local meditation center ("Sangha") before an invitation went out. Volunteers needed a shared tool to review references, move guests cleanly between waiting list, invited, paid, and canceled states, keep internal notes, and send batch email updates without accidentally emailing the wrong group or losing track of who changed what.

## How?

### Bilingual public site and waiting-list intake

The public side runs on server-rendered Phoenix templates styled with Bulma. A custom `SetLocale` plug picks English or Traditional Chinese from the query string, falls back to the Phoenix session, and finally inspects the browser's `Accept-Language` header, so switching languages once sticks across the site.

Guests register against a curated lookup table of 78 countries and 5 continents, enter their local center and reference contact, and can check their own status at `/check` or request a fresh confirmation email if the first one landed in spam.

<figure class="wide-figure">

![Waiting-list registration form for mahamudra.taipei showing the English and Russian 300-seat venue capacity notice, personal details fields, country selector, and Sangha reference section.](./screen-registration.png)

<figcaption>Public waiting-list intake form with the real English and Russian capacity notice posted once registrations exceeded the 300-seat hall.</figcaption>
</figure>

### Transactional guest state machine and back office

The volunteer back office lives under `/admin` as a React, Redux, and TypeScript single-page app talking to an Absinthe GraphQL endpoint protected by `Guardian`, `Speakeasy`, and `Bodyguard`.

Guest lifecycle transitions are enforced by a `Machinery` state machine covering `unverified`, `invited`, `backup`, `canceled`, and `paid`. Every state change runs inside a single PostgreSQL transaction that updates the guest and appends an audit record with the volunteer's user ID, a human-readable description, and the request IP stored in a PostgreSQL `inet` column via `ecto_network`. That way the status column and the audit trail can never drift apart.

<figure class="wide-figure">

![Taipei Mahamudra Management System guest list table displaying 115 international registrations color-coded by status across Taiwan, Europe, Asia, Australia, and the Americas. Demo data.](./screen-admin-guests.png)

<figcaption>Paginated volunteer back office showing international registrations color-coded by state, backed by Absinthe GraphQL and Scrivener pagination. Demo data.</figcaption>
</figure>

Because attendees registered from all over Europe and Asia, the search bar runs `unaccent(first_name || ' ' || last_name) ilike unaccent(...)` in PostgreSQL so typing plain ASCII still matches accented Polish, Czech, Hungarian, and German names. Coordinators can also export the roster as an RFC 4180 CSV with a leading UTF-8 BOM via `NimbleCSV` so Excel opens CJK and European characters cleanly.

<figure class="wide-figure">

![Guest detail view for Yu-Ting Lin showing Machinery state transition actions, resend confirmation button, shared admin notes, Sangha reference, and Asia/Taipei audit history with IP addresses. Demo data.](./screen-admin-guest-detail.png)

<figcaption>Guest dossier exposing only the state transitions and emails valid for an invited participant, alongside shared notes and the IP-logged audit timeline. Demo data.</figcaption>
</figure>

### Batch mail delivery and ECPay reuse

Course announcements went out through `Oban` and `Swoosh` using a dedicated `mailing` queue with 10 retries and a 300-second uniqueness window. Before sending any message, the mailer checks whether that template is legal for the guest's current status and records either delivery or failure on the guest's audit log. That pipeline handled confirmation waves, last-call reminders, early quarantine warnings, and finally Lama Ole's February 3 cancellation letter from Irkutsk.

For local Taiwanese ticket payments, I pulled in the `ecpay_elixir` library I had originally extracted while building Horizon-Sim a few months earlier. Production shipped as a `distillery` release managed by `mix_systemd` and `mix_deploy`.

The screenshots on this page come from booting the original codebase locally under Podman with the repository's real country and continent SQL tables plus 115 invented international registrations.
