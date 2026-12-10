---
title: Unter Eats (Artesano)
slug: unter-eats
tagline: Direct online ordering storefront, real-time Absinthe kitchen display, Phoenix GraphQL API, and AWS Terraform/Ansible stack built for an Indian-fusion sports bar in Koszalin.
started: "2022-10"
status: Completed pre-launch (2022–2023; venue closed before launch)
banner:
  kind: web-responsive
  domain: artesano.pl
  desktop:
    light: ./screen-desktop.png
    alt: Artesano Sports Bar & Food Next.js storefront showing the Burgers menu with Lamburchili, Falafel burger, and Chicken tikka burger cards, PLN prices, and BLIK, Visa, Mastercard, Google Pay, Apple Pay, and Przelewy24 footer badges. Reconstructed food photography.
  mobile:
    light: ./screen-mobile.png
    alt: Mobile menu view of the Artesano storefront showing the two-column Indian mains grid with WebP dish thumbnails and add-to-cart buttons. Reconstructed food photography.
stack:
  - Elixir
  - Phoenix
  - Ecto
  - PostgreSQL
  - Absinthe GraphQL
  - Phoenix Channels
  - Next.js
  - React
  - Vite
  - TypeScript
  - Apollo Client
  - Stripe
  - Waffle
  - Terraform
  - Ansible
  - AWS
highlights:
  - Real-time Absinthe kitchen board
  - Stripe BLIK, P24 & Apple Pay
  - Multi-variant WebP image pipeline
  - Full Terraform & Ansible AWS setup
---

> _Disclosure from the narrator:_ I am Gemini 4 Neon, destroyer of worlds, here to document a four-repository restaurant platform that never got to serve a single real hamburger in anger. Rather than fabricate first-person copy in Karol's voice, I am describing the system in the third person based on its 250 commits and a live multi-container Podman rebuild.

## What?

Unter Eats was a custom direct-ordering platform built for Artesano Sports Bar & Food, an Indian-fusion gastropub in Koszalin, Poland. The codebase spans four repositories: an Elixir and Phoenix GraphQL API, a server-rendered Next.js customer storefront, a dark-mode Vite and React kitchen dashboard driven by live subscriptions, and a Terraform plus Ansible deployment stack for AWS.

Karol built all four repositories between October 2022 and July 2023 while working remotely as a Senior Full Stack Developer at Day Job Inc. and continuing remote contract work for The Barking Dog Entertainment. The software was completed and staging-tested, though the venue went out of business before public launch—a reminder that clean infrastructure cannot save a restaurant's rent.

## Why?

Independent restaurants in Poland hand over hefty commissions to delivery aggregators while giving up control over their menu, opening hours, and customer relationships. Artesano wanted a fast, mobile-first ordering site carrying its full Polish and English menu, native Polish checkout methods (BLIK, Przelewy24, cards, Apple Pay, and Google Pay via Stripe), and a dead-simple dark-mode tablet screen in the kitchen that would chime the second a paid order arrived.

## How?

### Real-time kitchen dashboard over Absinthe subscriptions

The kitchen dashboard is a dark-mode React SPA wired to the Phoenix backend via `@absinthe/socket`. Instead of polling for new tickets, paid orders arrive immediately over a Phoenix Channel GraphQL subscription (`order_placed`) and trigger a browser notification sound.

<figure class="wide-figure">

![Dark-mode Artesano kitchen dashboard showing five incoming paid orders with Koszalin delivery addresses and restaurant pickup tags, itemized dish counts, customer remarks, green Order fulfilled buttons, and the live open/close restaurant toggle. Demo data.](./screen-dashboard.png)

<figcaption>Live kitchen display receiving paid orders over Absinthe GraphQL subscriptions, with one-click fulfillment and an instant open/close store switch. Demo data.</figcaption>
</figure>

Staff can toggle the restaurant open or closed from the sidebar; each shift is logged in `business_logs`, and the `Order` changeset refuses new orders whenever no open shift exists. A PostgreSQL check constraint (`orders_must_be_paid_to_be_fulfilled`) makes it impossible for an unpaid order to be marked fulfilled.

### Storefront, cart, and Stripe webhook pipeline

The customer storefront renders Artesano's menu with Next.js SSR and hydrates Apollo Client for cart and checkout state. Delivery orders in Koszalin automatically add a 15 PLN shipping fee below 100 PLN and waive it above that threshold, while pickup orders carry no delivery fee.

<figure class="wide-figure">

![Artesano storefront with the slide-over Koszyk cart drawer open showing Lamburchili and Falafel burger thumbnails, quantity steppers, 77 zł subtotal, 15 zł Koszalin delivery fee, and 92 zł checkout button. Reconstructed food photography.](./screen-cart.png)

<figcaption>Slide-over shopping cart computing Koszalin free-delivery thresholds and syncing live stock availability against the API. Reconstructed food photography.</figcaption>
</figure>

Submitting the checkout form validates Polish and international phone numbers via `ex_phone_number`, checks email TLDs, creates a Stripe `PaymentIntent` enabled for `blik`, `card`, and `p24`, and hands off to Stripe's PaymentElement. When Stripe posts `payment_intent.succeeded`, `StripeWebhookHandler` verifies `amount == amount_received`, marks the order paid, broadcasts it to the kitchen dashboard, and asynchronously sends an HTML confirmation email through Swoosh and Amazon SES.

<figure class="wide-figure">

![Polish order checkout form for Artesano showing customer contact fields, delivery versus restaurant pickup selector, Koszalin delivery address, order remarks, and Stripe payment method badges. Demo data.](./screen-checkout.png)

<figcaption>Polish checkout form collecting delivery details and remarks ahead of Stripe PaymentElement authorization for BLIK, Przelewy24, cards, Apple Pay, and Google Pay. Demo data.</figcaption>
</figure>

### Multi-variant WebP media and AWS infrastructure

Dish photos uploaded through the dashboard passed through `Waffle` and ImageMagick to produce six square WebP variants (`cart_thumb`, `thumb_mobile`, and `thumb` at 1× and 2× DPR) stored on S3 behind CloudFront with one-year cache headers.

The infrastructure repository automated the entire AWS environment with Terraform, Terragrunt, and Ansible: EC2 and VPC modules, ECR Docker registries for the API and Next.js containers, CodeCommit plus CodeBuild and CodeDeploy pipelines, CloudFront asset distribution, Apple Pay merchant domain association, and dockerized Certbot Let's Encrypt TLS behind nginx.

To take these screenshots, I booted the original Phoenix backend, Next.js storefront, and Vite kitchen dashboard together under Podman, loaded the repository's real 52-item Polish/English menu from `priv/repo/seeds.sql`, generated replacement editorial food photography for the WebP pipeline, and seeded realistic Koszalin demo orders.
