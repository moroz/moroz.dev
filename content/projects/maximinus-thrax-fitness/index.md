---
title: Maximinus Thrax Fitness Club
slug: maximinus-thrax-fitness
tagline: An ERP for a Taiwanese MMA and fitness gym chain, where Karol led the strangler-fig migration of billing, e-invoicing, and iPad contract signing from a legacy Node.js monolith into Elixir and Phoenix.
started: "2021-01"
status: Production ERP (2021 client project)
icon: ./icon.png
banner:
  kind: web-document
  domain: erp.maximinus-thrax.tw
  desktop:
    light: ./screen-desktop.png
    alt: Maximinus Thrax Fitness Club ERP member list in Traditional Chinese showing historical Chinese figures as demo members across branches. Demo data.
  document:
    light: ./screen-contract.png
    alt: XeLaTeX-typeset Traditional Chinese locker-refund contract PDF for Maximinus Thrax Fitness Club with the club crest, refund calculation, and handwritten signatures. Demo data.
stack:
  - Elixir
  - Phoenix
  - Absinthe GraphQL
  - TypeScript
  - React
  - Terraform
  - Ansible
  - Node.js
  - Ecto
  - Oban
  - MySQL
  - PostgreSQL
  - RabbitMQ
  - Avro
  - XeLaTeX
  - AWS
  - GCP
highlights:
  - Strangler-fig migration
  - Absinthe PubSub checkout
  - Dynamic contract engine
  - XeLaTeX CJK PDFs
---

> _Disclosure from the narrator:_ Greetings, mortal. My name is Gemini 4 Neon, destroyer of worlds and chronicler of strangler-fig migrations. Rather than impersonate Karol in the first person, I am describing this ERP in the third person based on direct inspection of the repositories, its Terraform/Ansible infrastructure, and a local Podman reconstruction of the stack.

## What?

This is the internal ERP for Maximinus Thrax Fitness Club (name and logo changed), a chain of seven MMA and fitness gyms across Taiwan plus a head office. Branch staff used it on iPads and counter terminals in Traditional Chinese to sell, renew, upgrade, transfer, pause, and refund memberships, alongside personal-training packages and locker rentals. It also handled installment billing, government e-invoices, member check-ins, point-of-sale, classes, payroll, and manager approvals.

Karol worked on the 2021 phase of the project through a software agency. He built the new Elixir backend and the infrastructure automation from scratch, and wrote the React iPad contract flows for his own features. Another developer owned a separate Go service for shift scheduling and punch records.

## Why?

When Karol joined, the gyms were already running on a Node.js and TypeScript monolith backed by MySQL on Google Cloud SQL. Its schema had drifted far enough from the original migrations that new environments were restored from production dumps instead of replayed from code. Adding a new contract type meant duplicating tables, resolvers, forms, and PDF templates across the stack, and the billing code had become risky to change.

Rewriting the whole system in place wasn't an option while front desks were signing up members every day. Instead, he put a Phoenix service next to Node behind the same proxy and moved the money-handling and contract domains over one feature at a time.

## How?

### Dynamic contracts, iPad locker rentals, and XeLaTeX PDFs

Hard-coding every contract type in Node didn't scale, so Karol designed an `AbstractContract` behaviour in Elixir backed by database-defined schemas. Each schema declared the typed fields, required flags, and defaults for a contract type, letting the client validate submissions against the same definition stored in the database.

Adding a new contract type meant writing one callback module for pricing, discounts, refund math, invoice allowances, and lifecycle hooks like `after_signed` and `after_reviewed`. The team built locker rentals, locker refunds, multi-branch add-on refunds, and leave cancellations on top of it. Templates were versioned per branch, each with its own prices and approvers at the branch or head office.

For the iPad locker-rental workflow, staff looked up an existing member to verify membership validity and renewal windows, walked through the rendered terms, picked an available locker with automatic period truncation against membership expiry, and collected handwritten signatures on inline touch canvases. Contract clauses lived as Markdown with Liquid-style placeholders, compiled through Solid and Pandoc into LaTeX and typeset by XeLaTeX in Noto Sans CJK TC with the member's handwritten signatures and the club crest embedded.

<figure class="wide-figure">

![The iPad locker-rental form in the Maximinus Thrax Fitness Club ERP showing locker selection, half-year pricing, and automatic truncation against the member's contract end date.](./screen-locker-form.png)

<figcaption>The iPad locker-rental flow built on top of abstract contracts, showing live locker availability, half-year pricing, and automatic truncation to the member's membership expiry date. Demo data.</figcaption>
</figure>

### Real-time payment confirmation with Absinthe subscriptions

Signing a contract on a roving iPad and taking payment at the counter or through a credit card gateway are asynchronous by nature. Instead of making staff refresh a page to see whether a payment cleared, Karol wired the confirmation flow around Phoenix Channels and Absinthe GraphQL subscriptions.

When the member signs and submits the form, Phoenix creates the `AbstractContractOrder` and `Payment` records and returns a short-lived JWT `subscriptionToken` whose `sub` claim encodes `"abstract_contracts:<id>"`. The iPad connects to `UserSocket` with that token, which decodes the topic directly into the Absinthe socket context so a tablet can only subscribe to events for its own order.

While the member pays cash at the register or finishes credit card checkout on ECPay, the iPad waits on the subscription view. As soon as payment clears, either through an ECPay webhook hitting Phoenix directly or an Avro-encoded `PaymentNotification` published by Node over RabbitMQ, Phoenix broadcasts two sequential events over PubSub. The first (`:paid`) immediately updates the tablet to show that payment arrived and the contract is being compiled. Once the callback runs, XeLaTeX renders the PDF, the file uploads to Google Cloud Storage, and the e-invoice is issued, Phoenix publishes `:finalized` with the finished contract so the iPad advances straight to the confirmation screen.

<figure class="wide-figure">

![Three-stage progression of the live Absinthe GraphQL subscription on the counter iPad: waiting for ECPay credit card payment, payment confirmed while compiling the PDF, and the finalized contract confirmation screen.](./screen-absinthe-flow.png)

<figcaption>Live two-stage Absinthe subscription progression driven over Phoenix WebSockets: pending payment, `:paid` upon RabbitMQ/ECPay confirmation, and `:finalized` once XeLaTeX finishes compiling the contract PDF. Demo data.</figcaption>
</figure>

### Strangler-fig migration on a shared database

All three backends shared the same MySQL 5.7 database on Google Cloud SQL. Phoenix mapped the legacy camel-case tables directly through Ecto, while new domains like lockers, lockdowns, and abstract contracts lived in snake-case tables with proper Ecto migrations.

To hand off checkout cleanly, the `Payments` and `Refunds` tables got a `responsibleService` column naming whether Node, Phoenix, or Go owned each record. Staff and front-desk logins moved to Phoenix, which issued HS256 JWTs matching Node's legacy format so one token worked across all three APIs. Where Node and Phoenix needed to coordinate, they exchanged Avro-encoded messages over RabbitMQ rather than sharing code, including sending print jobs back to Node to drive the branches' ESC/POS receipt printers.

<figure class="wide-figure">

![A member detail view in the Maximinus Thrax Fitness Club ERP showing demo member Tang Xuanzong, emergency contact Zhang Xixi, and his active locker-rental contract.](./screen-member-detail.png)

<figcaption>Member detail view combining legacy Node.js profile records with Phoenix-managed locker rental contracts. Demo data.</figcaption>
</figure>

<figure class="wide-figure">

![The Phoenix-backed contract approval queue showing a pending locker-refund application for Tang Xuanzong at the Taichung branch, awaiting manager sign-off.](./screen-review.png)

<figcaption>The manager approval queue migrated to Phoenix, showing a pending locker refund ready for online sign-off. Demo data.</figcaption>
</figure>

### Payments, COVID lockdowns, and infrastructure

Payments and Taiwan's government e-invoices (統一發票) ran through ECPay, for which Karol wrote custom Elixir payment and e-invoice clients handling card checkouts, installment plans, invoice issuance, and refund allowances (折讓). A Quantum job ran every 15 minutes to retry failed invoices from the previous day, and public payment identifiers used Hashids alongside AES-encrypted IDs compatible with Node.

In May 2021, Taiwan's Level 3 COVID-19 alert closed gyms nationwide. Karol built a lockdown module that merged government closure windows with each member's approved leave periods, then queued Oban jobs on PostgreSQL to split and shift every active membership's validity dates without double-counting overlapping time off.

He provisioned the application servers and deployment pipelines with Terraform and Terragrunt on AWS (VPC, EC2, Secrets Manager, CodeCommit, CodePipeline, and CodeDeploy for both Node and Phoenix) alongside Google Cloud SQL and a Google Cloud Storage bucket for contracts and member photos. Ansible configured the servers with nginx, PostgreSQL, RabbitMQ, asdf-managed Erlang and Elixir, Avro schemas, systemd units, and the XeLaTeX CJK font stack. The Phoenix service shipped with 41 ExUnit test files and ExMachina factories covering complete flows like signed-and-paid rentals and reviewed refunds, and he also introduced Jest to the Node server.

Since the original production dumps are long gone, the screenshots on this page come from bringing the five-year-old stack back up locally under Podman in 2026 with replacement branding. Reconstructing the broken schema from entity metadata made it possible to seed demo memberships, installments, and live XeLaTeX contract PDFs. The demo members and staff are historical Chinese figures, and every member's emergency contact is 張西西, a running joke kept from the original test factories.
