---
title: InJobs.pl
slug: injobs
tagline: A bilingual Polish and European job board built with Ruby on Rails, featuring PostgreSQL salary-range search, EU cross-border VAT checkout via Dotpay, and XML syndication to Jooble and Trovit.
started: "2017-04"
role: Lead full-stack developer
status: Production job board (2017–2018 client project)
banner:
  kind: web-responsive
  domain: injobs.pl
  desktop:
    light: ./screen-desktop.png
    alt: InJobs.pl homepage in Polish with the hero banner, quick links to jobs in Poland and abroad, candidate and employer registration buttons, and featured listings. Demo data.
  mobile:
    light: ./screen-mobile.png
    alt: Responsive mobile homepage of InJobs.pl showing the hamburger navigation, hero call to action, and stacked candidate and employer signup buttons. Demo data.
stack:
  - Ruby on Rails
  - PostgreSQL
  - Devise
  - CanCanCan
  - ActiveAdmin
  - Foundation 6
  - Haml
  - CarrierWave
  - AWS S3
  - Dotpay
  - RSpec
  - Capistrano
highlights:
  - Bilingual PL/EN job search
  - PostgreSQL numrange & hstore
  - EU VAT & Dotpay checkout
  - Jooble & Trovit XML feeds
---

## What?

InJobs.pl (internally `hatarake`) was a bilingual Polish and English recruitment marketplace connecting Polish candidates with employers inside Poland and across Western and Northern Europe. Candidates could browse offers without signing up, maintain a structured online CV with work history, education, skills, and uploaded resumes, and apply in one click. Employers published free listings and paid for optional 30-day promotions.

I built the application from April 2017 through April 2018 as the lead developer, writing 1,074 of the repository's 1,086 commits before handing it off.

## Why?

Polish tradespeople, drivers, caregivers, warehouse operators, and engineers looking for contracts in Germany, the Netherlands, Norway, Austria, or Switzerland mostly had to sift through noisy Facebook groups and fragmented agency pages. Foreign agencies recruiting Polish workers wanted a clean bilingual interface where they could post listings in euros or crowns, filter out language requirements when Polish team leads were on site, and buy promotion credits with proper EU reverse-charge VAT invoicing.

## How?

### Dual-market search backed by PostgreSQL ranges

The job catalog splits cleanly between domestic roles in Poland (filtered by the 16 Polish voivodeships) and international postings (filtered by destination country, region, industry, minimum pay, currency, and a "no foreign language required" toggle). Countries, provinces, industries, skills, and premium products all store parallel `name_pl` and `name_en` columns resolved against `I18n.locale`, so switching languages translates both the chrome and the reference taxonomy.

<figure class="wide-figure">

![InJobs.pl Jobs Abroad page switched to English showing the Frankfurt skyline header, country and industry filters, top destination country counts, and a yellow-highlighted PREMIUM listing in Utrecht. Demo data.](./screen-jobs-abroad.png)

<figcaption>The Jobs Abroad search view in English, aggregating active listings by destination country and surfacing highlighted category-top promotions. Demo data.</figcaption>
</figure>

Monthly salaries and hourly wages live in native PostgreSQL `numrange` columns (`[min,max]`), so minimum-salary filtering uses PostgreSQL's `@>` containment operator (`salary @> :min or lower(salary) > :min`) instead of juggling separate numeric columns. Keyword search expands common Polish and German spelling variations (such as `v`/`w` swaps and doubled `n`s) into a single `ILIKE ANY(ARRAY[...])` match against offer titles and cities.

<figure class="wide-figure">

![Job offer detail page for an industrial electrician in Hamburg showing Markdown-formatted responsibilities and requirements, monthly and hourly EUR ranges, German language tag, and NordBau Personal GmbH sidebar card. Demo data.](./screen-offer-detail.png)

<figcaption>Individual job listing rendering Markdown descriptions alongside structured monthly and hourly pay ranges, language tags, and employer contact details. Demo data.</figcaption>
</figure>

### Employer promotion ledger, EU VAT, and Dotpay webhooks

Employers and candidates share Devise authentication through Single Table Inheritance on `users`, with `CanCanCan` policies restricting role actions and gating the searchable candidate directory exclusively to active premium employers.

Paid promotions are tracked in a PostgreSQL `hstore` credit ledger on the employer record. Companies can purchase individual 30-day upgrades (Featured Employer, Homepage Premium Pro, Category-top Premium, Color Highlight, Facebook post, or newsletter Special Offer) or 5-, 10-, and 15-pack bundles in either PLN or EUR.

<figure class="wide-figure">

![Employer My Offers dashboard showing remaining promotion credits for homepage, category, and highlight upgrades alongside active promotion badges on each job listing. Demo data.](./screen-employer-offers.png)

<figcaption>Employer dashboard tracking remaining hstore promotion credits and active upgrade badges with batch promotion actions. Demo data.</figcaption>
</figure>

Checkout applies Polish and EU VAT rules automatically. Product prices are stored gross with 23% VAT; Polish taxpayers pay gross, while foreign EU legal entities checking out with `polish_taxpayer: false` are billed net (`price * 100 / 123`), with optional prepaid account balance deducted before sending the remainder to Dotpay.pl. When Dotpay posts a `completed` callback to `/api/dotpay/confirm_payment`, `DotpayPayment` verifies the SHA-256 signature against the merchant secret and atomically expands bundle SKUs into the employer's `premium_services` hstore.

<figure class="wide-figure">

![Employer shopping cart showing dual PLN and EUR line subtotals for homepage, highlight, and Facebook promotions alongside a prepaid balance deduction. Demo data.](./screen-employer-cart.png)

<figcaption>Multi-currency shopping cart displaying simultaneous PLN and EUR totals and prepaid promotional credit deductions prior to Dotpay checkout. Demo data.</figcaption>
</figure>

### Syndication feeds, ActiveAdmin, and testing

To give employers reach beyond organic search, the app exposed live XML syndication endpoints for Jooble (`/api/jooble/jobs_feed.xml`) and Trovit (`/api/trovit/trovit_feed.xml`). Resume uploads were handled by CarrierWave on S3 with `unoconv` document conversion, avatars supported interactive server-side cropping with MiniMagick, and operations staff managed employers, offers, orders, promotional balances, and XLSX mailing-list exports through ActiveAdmin.

The codebase was backed by 46 RSpec suites covering models, Dotpay signature validation, VAT math, authorization policies, and Capybara flows, and deployed with Capistrano and Phusion Passenger. The screenshots here come from booting the original Rails 5.1 app under Podman with real ISO 3166-1/3166-2 country and province tables, the real 2018 PLN/EUR price list from the repository's terms appendix, and invented companies, offers, and candidate CVs.
