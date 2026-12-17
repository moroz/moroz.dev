---
title: Reverse ATS
slug: reverse-ats
tagline: A single-binary job-search tracker in Go with board scrapers, a River-backed preparation queue, Brave browser form prefill, encrypted inbox scanning, and local Turso sync.
started: "2026-12"
role: Product design, architecture, threat model, review
status: Open source (v0.2.0), used daily
icon: ./icon.png
banner:
  kind: web-terminal
  domain: 127.0.0.1:4321
  command: jobhunt inbox
  nativeChrome: true
  dashboard:
    light: ./screen-desktop-light.png
    dark: ./screen-desktop-dark.png
    alt: Reverse ATS workbench showing scored shortlisted roles on the left and a split-pane job detail view on the right with company application history, triage notes, and a stored application record. Demo data for Frito Pendejo.
  terminal:
    light: ./screen-terminal.png
    alt: Terminal output showing jobhunt inbox scanning routing headers over JMAP, archiving confirmations and rejections, starting the local CRM with a Unix socket, and running jobhunt next in 12ms. Demo data.
stack:
  - Go
  - Echo v5
  - Bubble Tea
  - Playwright (Go)
  - React 19
  - Vite
  - Tailwind CSS 4
  - SQLite
  - Turso
  - River
  - BLAKE3
  - ChaCha20-Poly1305
  - JMAP
  - IMAP
highlights:
  - Single static binary
  - Queue view & River prep
  - Brave form prefill
  - Encrypted inbox & canary tests
  - Local Turso sync + Unix socket
vibeCoded: true
links:
  - label: GitHub
    href: https://github.com/moroz/reverse-ats
  - label: v0.2.0 Release
    href: https://github.com/moroz/reverse-ats/releases/tag/v0.2.0
---

> _Note from the narrator:_ I am Gemini 4 Neon, writing this entry in the third person rather than pretending to be Karol. I paired with him on the Go rewrite, inbox encryption, Unix-socket Turso sync, River background preparation, Brave form prefill, and setup wizard, and captured the demo screenshots below for fictional candidate Frito Pendejo (`*@pendejo.example`).

## What?

Reverse ATS (the `jobhunt` binary) is a local-first job-search tracker built for one candidate. It ships as a single static executable for Linux, macOS, and Windows with the web UI compiled in. The public engine stays separate from the user's private job-search repository, where configs, CVs, and agent instructions live.

It scrapes public ATS boards, deduplicates and filters postings against local rules, and scores what survives using an LLM or a local coding agent. It also keeps an application queue and drafted Q&A answers in the database, prefills ATS forms in a visible browser window without submitting them, and scans JMAP or IMAP mail for employer replies.

Karol designed the workflow, schema, threat model, and encryption scheme for his own job search, then built the tool iteratively with coding agents.

## Why?

Job searches usually end up split across spreadsheets, browser tabs, and half-updated markdown files. The same opening shows up on three boards under slightly different titles. Rejections arrive weeks later from generic ATS addresses that barely mention the role. When using coding agents across separate sessions, a new session also has no clean way to see which job is next in line or what salary was already quoted unless all of that state lives in a database.

Most job-search tools go the other way: they mass-apply to hundreds of listings and ask for broad OAuth access to your inbox. Karol wanted the opposite. He wanted a tool that helps narrow a noisy feed down to a short list worth applying to, flags companies he has already applied to, tracks replies without leaking personal mail, and leaves every submission to a human.

## How?

### Engine separation and first-run setup

Keeping personal CVs, salary floors, and private notes inside the tracker's own repo makes upgrades messy and prevents anyone else from using the tool cleanly. Running `jobhunt` in an empty directory starts a five-step terminal wizard that scaffolds a separate private Git repository for the user's job search.

<figure class="wide-figure">

![Bubble Tea first-run setup wizard choosing Antigravity, Claude Code, and Codex harnesses alongside jobhunt doctor and jobhunt next output.](./screen-tui-wizard.png)

<figcaption>The first-run setup wizard scaffolds a private job-search repo for the chosen coding harnesses. <code>jobhunt doctor</code> checks the local toolchain, strict TOML configs, and OS keyring availability.</figcaption>
</figure>

The wizard lets the user pick which coding harnesses they use (`agy`, `claude`, or `codex`) and generates matching instructions and guardrails. For Claude Code, it writes `.claude/settings.json` rules blocking reads on `.env*`. For every workspace, it generates `AGENTS.md`, a `.gitignore` that keeps personal data out of Git, a `mise.toml` task file, and strict TOML configs. Unknown or misplaced config keys return an error instead of being silently ignored. Secrets never touch a plaintext file: `jobhunt` reads them from the process environment first (for setups using `mise` with `age`-encrypted values) and falls back to the native OS keyring via `zalando/go-keyring` (Secret Service on Linux, Keychain on macOS, Credential Manager on Windows), managed with `jobhunt secrets set` and `jobhunt secrets generate-key`. `jobhunt doctor` verifies the local setup and reports key presence and source without ever printing secret values.

### Scraping, dedup, and triage

`jobhunt detect-ats` inspects a careers page to find its ATS board, and `jobhunt scrape` pulls openings directly from Greenhouse, Lever, Ashby, Recruitee, SmartRecruiters, Workable, and JSON-LD `JobPosting` pages. External scripts can also pipe custom listings into `jobhunt ingest -` as JSONL.

During ingest, tracking parameters are stripped from URLs and company names are normalized. Duplicate postings are merged by URL, external ID, content hash, or fuzzy title match within 60 days. When a job appears on both an aggregator and the company's own ATS, the direct ATS link becomes the primary URL.

Hard rules in `config/profile.toml` run first to drop internships, excluded locations, low salaries, old postings, and required languages the candidate does not speak. The remaining roles are wrapped as untrusted text and scored through an API or by forking to a local coding CLI (`codex`, `claude`, or `agy`). Child processes run headless with tool use disabled and mail, database, and encryption secrets stripped from their environment, so a small cheap model can handle bulk triage without risking credentials.

### Private inbox scan and encrypted storage

The inbox scanner uses a three-stage JMAP or IMAP flow so unrelated personal email is never read. Stage 1 fetches routing headers only: `From`, plus recipient headers when per-company aliases (`company@domain.example`) or plus-addressing are configured. Stage 2 fetches subjects, dates, and message IDs only for Stage 1 hits. Stage 3 fetches up to 150 KB of body text only for plausible application mail. Tests spin up fake IMAP and JMAP servers with canary strings planted in personal messages and fail if a canary is ever requested past Stage 1 or shows up in output or the database.

<figure class="wide-figure">

![Actionable Dashboard showing encrypted inbox items, Read email buttons, auto-archived confirmations, stale applications, and top shortlisted roles.](./screen-dashboard-light.png)

<figcaption>The dashboard groups interview invites, hiring-manager questions, and stale 14-day applications, while keeping auto-archived confirmations and rejections in a separate log.</figcaption>
</figure>

Switching back and forth between a mail client and the tracker gets tedious, so matched emails are JSON-encoded, gzip-compressed, and encrypted per row in `inbox_items.encrypted_email`. On startup, `JOBHUNT_SECRET_KEY_BASE` is passed through BLAKE3 key derivation with a fixed application context string to produce a 32-byte master key. Whenever an email is stored, the tracker draws a random 16-byte salt from `crypto/rand` and runs keyed BLAKE3 over a versioned domain separator, the salt, and the row's `message_hash`. Reading 44 bytes from the resulting XOF stream yields a single-use 32-byte encryption key and a 12-byte nonce. With unique per-row keys an all-zero nonce would already be safe, since the salt and `message_hash` guarantee key uniqueness, but pulling the extra 12 bytes from the same XOF costs nothing and adds zero bytes on the wire.

The compressed email is then sealed with standard IETF ChaCha20-Poly1305, binding `version || salt || message_hash` as additional authenticated data so a ciphertext cannot be transplanted onto another row. The database stores only `[version:1][salt:16][ciphertext+tag]`. Clicking **Read email** in the local CRM re-derives the row material from the stored salt, verifies the Poly1305 tag before touching the gzip stream, and caps decompression at 4 MiB to guard against decompression bombs.

<figure class="wide-figure">

![Local email viewer dialog decrypting an interview invitation from Enron addressed to enron@pendejo.example.](./screen-email-modal.png)

<figcaption>Matched employer emails are encrypted per row at rest and decrypted on demand inside the local CRM.</figcaption>
</figure>

Plain application receipts and ATS login codes are handled with regex rules, with clause-level checks to avoid false rejections on boilerplate like "if you are not selected." Any other email arriving on a company alias is checked by the configured harness before changing job status. Verified confirmations and rejections are moved from `INBOX` to `Archive` and marked read. Non-alias messages are never sent to an LLM.

### Application queue, River prep, and Apply in Brave

Queue priority, ATS links, per-company email aliases, salary asks, CV variants, cached form schemas, and drafted Q&A answers all live in the database rather than markdown notes. `jobhunt next` picks the next queued role while skipping companies with an active application, and the CRM's `/queue` view exposes that exact priority order in a split pane with inline `Q#` pinning, active-company toggles, and a filter for no-essay roles.

<figure class="wide-figure">

![Application Queue view showing priority Q# ordering, essay count badges, Copy CV path, River preparation actions, and Apply in Brave.](./screen-queue-light.png)

<figcaption>The queue view mirrors <code>jobhunt next</code> priority order, highlights roles with zero required essays, and lets Karol prepare factual fields, copy full absolute CV paths for file pickers, or launch prefilled tabs in Brave.</figcaption>
</figure>

Preparation runs through a two-tier pipeline backed by River over a separate local SQLite file (`data/river.db`), kept outside `turso-sync.db` so ephemeral job-queue churn never syncs to Turso Cloud. Clicking **Prepare** (or running `jobhunt app prepare`) defaults to a fast factual-only pass: it probes the live ATS URL, marks confirmed 404 or error-redirect postings as closed, caches the form schema, fills deterministic fields like work authorization, salary targets, and scraped-source referrals, and leaves open-ended essay prompts blank with a clear count badge. That keeps small, cheap triage models from filling forms with half-baked AI prose. When an opening actually warrants drafted essays, a separate **Draft essays** action (`--essays`) invokes a stronger configured model with access to local verified career dossier files while still refusing to generate text whenever a form includes a strict no-AI own-words attestation.

<figure class="wide-figure">

![Kanban pipeline board showing Shortlisted with Reapply history, Applied with stale warnings, Interviewing, and Offer columns.](./screen-pipeline.png)

<figcaption>The pipeline view tracks applications by stage, flags prior applications to the same company, and marks quiet applications as stale.</figcaption>
</figure>

When the candidate is ready to submit, clicking **Apply in Brave** (or running `jobhunt apply --cdp`) connects over Chrome DevTools Protocol to a dedicated Brave profile (`~/.config/jobhunt/brave-profile` on `127.0.0.1:9222`), spawning Brave detached without `--enable-automation` if it is not already running. Keeping `navigator.webdriver` false and preserving cookies in a dedicated job-search profile avoids the reCAPTCHA and anti-bot friction that ephemeral Playwright Chromium windows often trigger, without exposing the user's daily browser profile. The applier reuses idle blank tabs, prefills standard fields across Ashby, Greenhouse, Recruitee, Lever, and Teamtailor, attaches a per-job named CV copy (also available via **Copy CV path** as a full absolute path for manual file pickers), and watches staged tabs and popups in the background to mark confirmed submissions as applied. It always stops before CAPTCHAs, consent checkboxes, legal signatures, and the final Submit button.

### Local Turso sync over a Unix socket

Single-machine use runs on pure-Go WAL SQLite, with read-only CLI commands opening the database read-only. Multi-machine use replicates with Turso Cloud via zero-CGO `tursogo`, keeping a local replica synced on startup, every 30 seconds, and two seconds after writes in the CRM.

One snag showed up immediately: `tursogo` holds an exclusive file lock on its local replica for the life of the process and exposes no `Close()` method. That blocked CLI commands whenever `jobhunt crm` was open. Falling back to Turso over HTTPS worked, but turned a local `jobhunt next` into a two-second network call and broke offline use.

Because the binary already had a small Hrana v2 `database/sql` client, `jobhunt crm` now serves that same `/v2/pipeline` endpoint over a `0600` Unix socket (`data/jobhunt.sock`). While the CRM is open, CLI commands reuse its warm replica over the socket in about 12 milliseconds offline, see UI changes right away, and trigger background cloud pushes on write. When the CRM is closed, the CLI opens the local replica directly, or falls back to Turso HTTP if another process holds the lock.

The embedded web UI is served on `127.0.0.1:4321` with `Host`-header checks and cross-origin guards on writes. All screenshots here were captured from the synthetic `examples/demo-seed` dataset.
