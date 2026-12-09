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

## What?

Unter Eats was a custom direct-ordering system built for Artesano Sports Bar & Food, an Indian-fusion gastropub in Koszalin, Poland. It spanned four repositories: an Elixir and Phoenix GraphQL API, a server-rendered Next.js customer storefront, a dark-mode Vite and React kitchen dashboard with live order subscriptions, and a Terraform plus Ansible deployment stack on AWS.

I built all four repositories between October 2022 and July 2023. The software was completed and tested on staging, though the restaurant went out of business before the public launch.

## Why?

Independent restaurants in Poland pay steep commissions to aggregator apps while losing direct control over their menu, hours, and customer relationships. Artesano wanted a fast mobile-first ordering site carrying their full Polish and English menu, native Polish checkout methods (BLIK, Przelewy24, cards, Apple Pay, and Google Pay through Stripe), and a simple tablet-friendly screen in the kitchen that would chime the second a paid order came in.

## How?

### Real-time kitchen dashboard over Absinthe subscriptions

The kitchen dashboard is a dark-mode React SPA connected to the Phoenix backend via `@absinthe/socket`. Rather than polling for new orders, paid orders arrive immediately over a Phoenix Channel subscription (`order_placed`) and trigger a browser notification sound.

<figure class="wide-figure">

![Dark-mode Artesano kitchen dashboard showing five incoming paid orders with Koszalin delivery addresses and restaurant pickup tags, itemized dish counts, customer remarks, green Order fulfilled buttons, and the live open/close restaurant toggle. Demo data.](./screen-dashboard.png)

<figcaption>Live kitchen display receiving paid orders over Absinthe GraphQL subscriptions, with one-click fulfillment and an instant open/close store switch. Demo data.</figcaption>
</figure>

Staff can toggle the restaurant open or closed in one click; each shift is recorded in `business_logs`, and the `Order` changeset refuses new orders whenever no open shift exists. A PostgreSQL check constraint (`orders_must_be_paid_to_be_fulfilled`) prevents unpaid orders from ever being marked fulfilled.

### Storefront, cart, and Stripe webhook pipeline

The customer storefront renders the restaurant's menu with Next.js SSR and hydrates Apollo Client for cart and checkout state. Delivery orders in Koszalin automatically add a 15 PLN shipping fee below 100 PLN and waive it above that threshold, while pickup orders skip delivery fees.

<figure class="wide-figure">

![Artesano storefront with the slide-over Koszyk cart drawer open showing Lamburchili and Falafel burger thumbnails, quantity steppers, 77 zł subtotal, 15 zł Koszalin delivery fee, and 92 zł checkout button. Reconstructed food photography.](./screen-cart.png)

<figcaption>Slide-over shopping cart computing Koszalin free-delivery thresholds and syncing live stock availability against the API. Reconstructed food photography.</figcaption>
</figure>

Submitting the checkout form validates Polish and international phone numbers via `ex_phone_number`, checks email TLDs, creates a Stripe `PaymentIntent` enabled for `blik`, `card`, and `p24`, and hands off to Stripe's PaymentElement. When Stripe posts `payment_intent.succeeded`, `StripeWebhookHandler` verifies `amount == amount_received`, marks the order paid, broadcasts it to the kitchen dashboard, and sends an HTML confirmation email asynchronously via Swoosh and Amazon SES.

<figure class="wide-figure">

![Polish order checkout form for Artesano showing customer contact fields, delivery versus restaurant pickup selector, Koszalin delivery address, order remarks, and Stripe payment method badges. Demo data.](./screen-checkout.png)

<figcaption>Polish checkout form collecting delivery details and remarks ahead of Stripe PaymentElement authorization for BLIK, Przelewy24, cards, Apple Pay, and Google Pay. Demo data.</figcaption>
</figure>

### Multi-variant WebP media and AWS infrastructure

Dish photos uploaded through the dashboard ran through `Waffle` and ImageMagick to generate six square WebP sizes (`cart_thumb`, `thumb_mobile`, and `thumb` at 1× and 2× DPR) stored on S3 behind CloudFront with one-year cache headers.

The infrastructure repository automated the whole AWS footprint with Terraform, Terragrunt, and Ansible: EC2 and VPC modules, ECR Docker registries for the API and Next.js containers, CodeCommit plus CodeBuild and CodeDeploy pipelines, CloudFront asset hosting, Apple Pay merchant domain association, and dockerized Certbot Let's Encrypt TLS behind nginx.

The screenshots on this page come from booting the original backend, Next.js storefront, and Vite dashboard locally under Podman with the repository's real 52-item Polish/English menu, reconstructed food photography, and invented Koszalin demo orders.
