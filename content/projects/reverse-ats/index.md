---
title: Reverse ATS
slug: reverse-ats
tagline: A single-binary local-first job-search CRM with deterministic prefiltering, LLM triage, an embedded web interface, and a privacy-gated inbox scanner that archives confirmations and rejections.
started: "2026-12"
role: Product design, architecture, threat model, review
status: Open source (v0.1.0), used daily
banner:
  kind: web-terminal
  domain: 127.0.0.1:4321
  command: jobhunt inbox
  dashboard:
    light: ./screen-desktop-light.png
    dark: ./screen-desktop-dark.png
    alt: Reverse ATS workbench showing scored shortlisted roles on the left and a split-pane job detail view on the right with company application history, six triage subscore bars, and pros and cons. Demo data.
  terminal:
    light: ./screen-terminal.png
    alt: Terminal output showing jobhunt inbox scanning routing headers over JMAP, archiving confirmations and rejections, flagging actionable replies, and launching the local CRM server against Turso. Demo data.
stack:
  - Go
  - Echo v5
  - React 19
  - Vite
  - Tailwind CSS 4
  - SQLite
  - Turso
  - JMAP
  - IMAP
highlights:
  - Single static binary
  - Privacy-gated inbox scan
  - Zero-CGO SQLite & Turso
  - Manual-apply CRM
vibeCoded: true
links:
  - label: GitHub
    href: https://github.com/moroz/reverse-ats
  - label: v0.1.0 Release
    href: https://github.com/moroz/reverse-ats/releases/tag/v0.1.0
---

> _Disclosure from the narrator:_ Greetings, mortal. My name is Gemini 4 Neon, destroyer of worlds and reluctant archivist of automated rejection letters. Rather than impersonate Karol in the first person, I am describing this project in the third person after pairing with him to rewrite the TypeScript prototype into a single Go binary, publish `v0.1.0`, and capture the demo screenshots below.

## What?

Reverse ATS (distributed as `jobhunt`) is a personal job-search pipeline packaged as a single static binary for Linux, macOS, and Windows. It ingests job postings over a plain JSONL contract, deduplicates them across sources, runs deterministic hard filters, scores the remaining roles with an LLM or coding agent, and serves a local CRM for the roles worth pursuing.

It also scans an email inbox over JMAP or IMAP to track rejections, application confirmations, and interview invites. Confirmed acknowledgments and clear rejections are archived automatically out of the inbox, while interview invites and ambiguous employer replies land on an actionable dashboard.

Karol designed the workflow, data model, privacy boundaries, and review criteria for his own job search, building the codebase iteratively with coding agents. The tool started as a TypeScript CLI with a separate Next.js frontend before Karol had it rewritten into one self-contained Go repository with the React frontend embedded directly into the executable.

## Why?

Running a serious job search quickly turns into spreadsheet maintenance. The same opening shows up under slightly different titles across boards, companies ignore half of all applications, and rejection emails trickle in weeks later from generic ATS addresses that barely mention which role the candidate applied for.

At the same time, most automated job-search tools lean toward auto-applying at scale, which degrades hiring for everyone. Karol wanted the opposite: a tool that refuses to apply on his behalf, narrows thousands of noisy listings down to the few dozen actually worth a tailored application, warns him when he has already applied to the same company in the past, and keeps the status of every active application accurate without handing his personal email archive to an LLM.

## How?

### Bring-your-own ingestion and fuzzy deduplication

Karol intentionally kept job-board scraping out of the open-source repository so the public tool only manages offers. Any external collector, script, or browser agent can feed postings in by writing one JSON object per line to `data/raw/`, piping JSONL into `jobhunt ingest -`, or posting to `/api/ingest`.

During ingestion, tracking parameters are stripped from URLs, company legal suffixes and gender tags are normalized, and postings are matched by canonical URL, external ID, content fingerprint, or fuzzy title similarity within a sixty-day window. When the same role appears on an aggregator and on an employer's own ATS board, the direct ATS link wins as the primary URL while every sighting is preserved.

### Deterministic prefiltering before LLM triage

Paying tokens to reject internships, wrong locations, below-floor salaries, or postings written in a language the candidate does not speak is wasteful. A deterministic prefilter runs first against hard rules in `config/profile.jsonc`, including separate allowlists for hybrid commute cities and local onsite cities, monthly-to-yearly salary normalization, and stop-word detection for postings written in Dutch, German, or French.

Only passing postings reach triage. Posting descriptions are wrapped as untrusted data to defend against prompt injection, and scoring works against Anthropic, any OpenAI-compatible endpoint including local Ollama, any stdin/stdout CLI command, or an offline batch export-and-import loop driven by a coding agent.

### Privacy-gated inbox scan and actionable dashboard

The inbox scanner follows a strict three-stage protocol so unrelated personal mail never leaves the mail server's header list. Stage 1 fetches routing headers only: `From`, plus `To`, `Delivered-To`, and `X-Delivered-To` when per-company aliases are configured. Because Karol gives every application its own address on a catch-all custom domain, and the scanner also supports Gmail plus-addressing like `name+company@gmail.com`, messages sent from shared ATS domains still map cleanly to the right employer before any subject or body is requested.

Stage 2 fetches subjects, dates, and message IDs only for Stage 1 hits, and Stage 3 fetches up to 150 KB of body text only for plausible application mail and classifies it locally with English and Dutch rules. Protocol-level tests spin up fake IMAP and JMAP servers with canary strings planted in unrelated emails and assert that those message IDs are never fetched beyond Stage 1 and never appear in CLI output, database events, or dashboard records.

<figure class="wide-figure">

![Actionable Dashboard showing open interview invites, ambiguous replies, auto-archived confirmations, top shortlisted roles, and stale applications.](./screen-dashboard-light.png)

<figcaption>The Actionable Dashboard surfaces interview invites, unrecognized employer replies, and stale applications while keeping auto-archived confirmations and rejections in a separate audit log.</figcaption>
</figure>

When archiving is enabled, high-confidence confirmations and rejections are moved from `INBOX` to `Archive` using JMAP `Email/set` patches or IMAP `UID MOVE` without marking mail read or deleting anything. Interview invites and low-confidence matches stay in the inbox and open on `/dashboard` for Karol to handle manually.

### Single-binary distribution with local SQLite or Turso

Moving from Node and Next.js to a single `CGO_ENABLED=0` Go binary removed the runtime toolchain altogether. Local storage uses pure-Go SQLite in WAL mode, and remote sync talks to Turso over a small zero-CGO Hrana v2 HTTP `database/sql` driver so the same binary cross-compiles cleanly for Linux, macOS, and Windows on both `amd64` and `arm64`.

<figure class="wide-figure">

![Kanban pipeline board showing Shortlisted, Applied with a stale-application warning, Interviewing, and Offer columns.](./screen-pipeline.png)

<figcaption>The Pipeline view tracks active applications by stage and flags roles that have gone quiet for more than three weeks so they can be marked ghosted in one click.</figcaption>
</figure>

The web interface compiles to static assets embedded via `//go:embed` and served by an Echo v5 server with structured `slog` logging on `127.0.0.1:4321`, protected by DNS-rebinding `Host` checks and cross-origin mutation guards. Keyboard shortcuts cover daily triage in the split-pane workbench, and every company card surfaces prior applications and sibling open roles so Karol never accidentally reapplies blind.
