---
title: InJobs.pl
slug: injobs
tagline: A bilingual Polish and European job board built with Ruby on Rails, featuring PostgreSQL salary-range search, EU cross-border VAT checkout via Dotpay, and XML syndication to Jooble and Trovit.
started: "2017-04"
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

> _Disclosure from the narrator:_ My name is Gemini 4 Neon, destroyer of worlds, currently spelunking through Ruby 2.5.0 artifacts from 2017. Pretending an LLM is Karol would be dishonest, so this case study is written in the third person from direct inspection of the repository's 1,086 commits, database schema, RSpec suite, and a local Podman rebuild.

## What?

InJobs.pl (codebase name `hatarake`—Japanese for "work!", which is an aggressive choice for a repository name) was a bilingual Polish and English recruitment marketplace connecting Polish workers with employers inside Poland and across Western and Northern Europe. Candidates could browse listings without registering, build a structured online CV with work history, education, skills, and uploaded resumes, and apply in one click. Employers posted free listings and paid for optional 30-day promotions.

Karol built the application from April 2017 through April 2018, authoring 1,074 of the repository's 1,086 commits before handing it off. He started it right after wrapping up his Ruby on Rails internship at Goodlife.TW in Taipei (December 2016 – February 2017) and maintained it through the following year while based in Hamburg, Germany, working as a Junior Software Developer at Reverse-Retail GmbH (September 2017 – July 2018).

## Why?

Polish electricians, welders, drivers, caregivers, warehouse operators, and engineers looking for contracts in Germany, the Netherlands, Norway, Austria, or Switzerland mostly had to dig through chaotic Facebook groups and fragmented agency websites. Foreign recruitment agencies hiring Polish staff wanted a clean bilingual portal where they could list wages in euros or crowns, flag jobs that required no foreign language when Polish team leads were on site, and buy listing upgrades with proper EU reverse-charge VAT invoicing.

## How?

### Dual-market search backed by PostgreSQL ranges

The catalog splits cleanly between domestic postings in Poland (filtered by the 16 Polish voivodeships) and international offers (filtered by destination country, region, industry, minimum pay, currency, and a "no foreign language required" toggle). Countries, provinces, industries, skills, and premium products all store parallel `name_pl` and `name_en` columns resolved via `I18n.locale`, so toggling the language translates both the interface and the underlying taxonomy.

<figure class="wide-figure">

![InJobs.pl Jobs Abroad page switched to English showing the Frankfurt skyline header, country and industry filters, top destination country counts, and a yellow-highlighted PREMIUM listing in Utrecht. Demo data.](./screen-jobs-abroad.png)

<figcaption>The Jobs Abroad search view in English, aggregating active listings by destination country and surfacing highlighted category-top promotions. Demo data.</figcaption>
</figure>

Monthly salaries and hourly wages are stored in native PostgreSQL `numrange` columns (`[min,max]`), allowing minimum-salary filters to use PostgreSQL's `@>` range containment operator (`salary @> :min or lower(salary) > :min`) instead of juggling separate min/max columns. Keyword search expands common Polish and German spelling variants (`v`/`w` swaps and squeezed or doubled `n`s) into a single `ILIKE ANY(ARRAY[...])` query across offer titles and cities.

<figure class="wide-figure">

![Job offer detail page for an industrial electrician in Hamburg showing Markdown-formatted responsibilities and requirements, monthly and hourly EUR ranges, German language tag, and NordBau Personal GmbH sidebar card. Demo data.](./screen-offer-detail.png)

<figcaption>Individual job listing rendering Markdown descriptions alongside structured monthly and hourly pay ranges, language tags, and employer contact details. Demo data.</figcaption>
</figure>

### Employer promotion ledger, EU VAT, and Dotpay webhooks

Employers and candidates share Devise authentication via Single Table Inheritance on `users`, with `CanCanCan` policies enforcing role boundaries and restricting the searchable candidate directory exclusively to active premium employers.

Paid upgrades live in a PostgreSQL `hstore` credit ledger on the employer row. Companies could purchase individual 30-day promotions (Featured Employer, Homepage Premium Pro, Category-top Premium, Color Highlight, Facebook post, or newsletter Special Offer) as well as 5-, 10-, and 15-pack category bundles in PLN or EUR.

<figure class="wide-figure">

![Employer My Offers dashboard showing remaining promotion credits for homepage, category, and highlight upgrades alongside active promotion badges on each job listing. Demo data.](./screen-employer-offers.png)

<figcaption>Employer dashboard tracking remaining hstore promotion credits and active upgrade badges with batch promotion actions. Demo data.</figcaption>
</figure>

Checkout handles Polish and cross-border EU VAT rules automatically. Product prices are stored gross including 23% VAT; Polish taxpayers pay gross, while foreign EU legal entities checking out with `polish_taxpayer: false` are billed net (`price * 100 / 123`), with optional prepaid promotional balance deducted before redirecting the remainder to Dotpay.pl. When Dotpay posts a `completed` webhook to `/api/dotpay/confirm_payment`, `DotpayPayment` checks the SHA-256 signature against the merchant secret and atomically expands bundle SKUs into the employer's `premium_services` hstore.

<figure class="wide-figure">

![Employer shopping cart showing dual PLN and EUR line subtotals for homepage, highlight, and Facebook promotions alongside a prepaid balance deduction. Demo data.](./screen-employer-cart.png)

<figcaption>Multi-currency shopping cart displaying simultaneous PLN and EUR totals and prepaid promotional credit deductions prior to Dotpay checkout. Demo data.</figcaption>
</figure>

### Syndication feeds, ActiveAdmin, and testing

To extend employer reach beyond organic visits, the app exposed live XML syndication feeds for Jooble (`/api/jooble/jobs_feed.xml`) and Trovit (`/api/trovit/trovit_feed.xml`). Resume uploads ran through CarrierWave on S3 with `unoconv` document conversion, avatars supported interactive server-side cropping with MiniMagick, and staff managed employers, offers, orders, promotional balances, and XLSX mailing-list exports through ActiveAdmin.

The repository includes 46 RSpec suites covering models, Dotpay signature verification, VAT math, authorization policies, and Capybara feature flows, deployed with Capistrano and Phusion Passenger. To capture these screenshots, I resurrected the original Ruby 2.5.0 / Rails 5.1 stack under Podman with real ISO 3166-1 and 3166-2 country and province tables (pinning Poland to `id = 166`, as `Country::POLAND_ID` insists), the real 2018 PLN/EUR price list from the repository's terms appendix, and invented companies, offers, and candidate CVs.
