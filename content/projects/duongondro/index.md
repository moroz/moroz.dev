---
title: Duongöndro
slug: duongondro
tagline: "An open-source, end-to-end encrypted meditation and ngöndro tracker for iOS and Android, with opt-in friend streaks and passkey-unlocked sync."
started: "2026-10"
role: Architecture, iOS & Android apps, Go backend, cryptography
status: Live on TestFlight (iOS) and GitHub Releases (Android)
icon: ./icon.png
cover: ./screens.png
coverAlt: Duongöndro endless knot emblem and tagline — Next-gen ngöndro tracker with opt-in public shaming.
stack:
  - SwiftUI
  - GRDB / SQLite
  - CryptoKit
  - Kotlin
  - Jetpack Compose
  - Go
  - Echo v5
  - PostgreSQL 18
  - sqlc
  - OpenAPI
  - WebAuthn / PRF
  - FreeBSD
highlights:
  - End-to-end encrypted
  - Passkey PRF unlock
  - Native iOS & Android
  - Open source
links:
  - label: duongondro.app
    href: https://duongondro.app
  - label: iOS beta (TestFlight)
    href: https://testflight.apple.com/join/gqF4Sj3C
  - label: GitHub (Duongondro)
    href: https://github.com/Duongondro
order: 0
---

## What?

In Tibetan Buddhism, _ngöndro_ (Tib. སྔོན་འགྲོ, &lsquo;that which goes first&rsquo;) is a set of four foundational meditation practices.
Each of those contains a part that is repeated: prostrations, a hundred-syllable mantra, a seven-point mandala of colored rice and semi-precious stones, or a seven-verse aspiration prayer to the guru.
Each practice is traditionally repeated 111,111 times. At 300 repetitions every day, each practice takes about a year. At a more casual pace, the entirety of _ngöndro_ can take several decades to conclude.

The primary bottleneck for a swift _ngöndro_ practice is that an overwhelming majority of practitioners are human (a bummer innit) and, as such, subject to the vicissitudes of conditioned existence.
Duongöndro is a heroic endeavor to weaponize modern humans' dopamine-seeking behavior against the very forces that keep us up scrolling TikToks at 4 AM on a Wednesday.

Duongöndro is an open-source counter built for that kind of multi-year daily practice on iPhone (iOS 16+) and Android (Android 9+). It has native SwiftUI and Jetpack Compose apps, a Go backend, and ten interface languages. People are already using it daily through TestFlight on iOS and signed APKs from GitHub Releases on Android.

You can use the app completely offline without an account. If you want to sync across phones or keep each other honest with friends, you sign up with a passkey and connect using a friendship link or QR code. Streaks stay private until you turn them on for a specific practice. Once you do, friends can opt in to get notified when you finish a session, or poke you once a day if you haven't practiced yet. There is no member directory, no public feed, and no analytics.

## Why?

I started doing my own ngöndro all the way back in 2008. Back then, for most practicioners, the

Because a ngöndro count represents years of daily work, losing a user's history would be the worst bug the app could have. At the same time, practice counts are personal, and even belonging to a Buddhist app is private information.

Back in 2022 I hand-wrote a rough SwiftUI prototype called `ngondro-tracker`. The reboot started from a bet with a friend: I would track my Dorje Sempa in daily streaks, and they would get a push notification every time I finished until peer pressure got them practicing too. The name came straight from that idea: Duolingo's streaks and nagging reminders applied to _ngöndro_. I wanted streaks to be shareable between friends while keeping actual counts, notes, rounds, and targets unreadable to anyone else, including the server.

The codebase itself was built using Claude Opus 5.5. My role was driving the product design, threat model, architecture, specs, adversarial reviews, and real-device testing across both platforms.

## How?

### Offline-first storage and streaks

Sessions are saved to SQLite on the phone first, using GRDB on iOS and `SQLiteOpenHelper` on Android. That way the app works with no internet connection on a retreat, and if you later create an account, it just marks your existing rows as unsynced and uploads them. Supporting Android 9 meant avoiding `INSERT ... ON CONFLICT` because Android 9 ships with SQLite 3.22, so the Android store updates first and inserts if nothing matched.

Sync uses PostgreSQL 18 transaction IDs (`pg_snapshot_xmin`) together with a database generation ID. If the server is ever restored from a backup, the generation ID changes and clients automatically do a full resync instead of missing writes.

Streak logic across time zones has a lot of edge cases, so the rules live in a single specification with a shared test suite (`streak-cases.json`) that Go, Swift (`DuongondroCore`), and Kotlin (`:core`) all run against. It handles DST transitions, crossing the International Date Line, sessions logged before 2:00 AM (which count for the previous day), and manual count corrections that fix your lifetime total without affecting daily counts or streaks.

### Encryption and passkey unlock

Duongöndro builds on the end-to-end encryption from [CodeShare](/portfolio/codeshare/) and closes a gap that was left open there: preventing a compromised session or server from quietly registering a rogue device.

Each device generates a hardware-backed NIST P-256 key (Secure Enclave on iOS, StrongBox or TEE Keystore on Android) that receives ECDH-wrapped secrets. On top of that, each user has a software Ed25519 identity key that signs their device list, public streaks, invites, key wraps, and recovery boxes. Practice sessions and deletions (stored as tombstones) are padded to 256-byte multiples and encrypted on the phone with ChaCha20-Poly1305, with the session ID, user ID, and key version bound into the AAD.

To make moving to a new phone painless, signing in with a passkey uses the WebAuthn PRF extension to unwrap an intermediate user key (`U`) directly on the device. The PRF secret never leaves the phone, and the server rejects any payload containing `prf.results`. Because a new phone doesn't have a pinned identity key yet, the Ed25519 public key is bound into the passkey box's AAD so the server can't swap in a fake identity. If a password manager doesn't support PRF, users fall back to a word-based recovery code. Go, CryptoKit on iOS, and Tink on Android are all verified against the same byte-for-byte test vectors (`vectors.json`).

### Backend, encryption at rest, and GDPR tests

The server is a single Go binary behind Caddy on FreeBSD, generated from a 51-operation OpenAPI spec with `oapi-codegen` and backed by PostgreSQL 18. It also serves the static landing page and generates `apple-app-site-association` and `assetlinks.json` at runtime.

For metadata the server does have to read, such as display names, email addresses, push tokens, and public keys, columns are encrypted at rest with XChaCha20-Poly1305 (with the table name, column name, and row primary key in the AAD) and looked up via HMAC-SHA256 blind indexes.

Four automated tests guard these rules as the schema changes:

- `TestEveryColumnIsClassified` fails if any new text, bytea, or JSON column isn't encrypted, blind-indexed, or explicitly marked plain.
- `TestDumpRevealsNoSealedPlaintext` runs `pg_dump` on a populated test database and verifies nothing sealed leaks in plaintext.
- `TestExportCoversEveryTable` checks `information_schema` so GDPR exports never miss a new table.
- `TestPurgeLeavesNoTrace` checks every UUID column after account deletion, and a hashed `purge_log` lets `reapply-purges` strip deleted accounts again if a backup is restored.

### Invites, QR codes, and push notifications

Friendship codes are 7-day reusable links or QR codes in the form `HTTPS://DUONGONDRO.APP/I/<id>#<secret>`. Because the secret lives in the URL fragment, it never hits server logs, and the recipient's phone uses it to verify an HMAC over the inviter's identity key. Using uppercase Crockford base32 and mixed-segment QR encoding with Nayuki's generator fits the whole URL into a Version 3 (29×29) QR code that scans easily in low light.

Push notifications over APNs and FCM only send localization keys and arguments rather than practice text. A discreet mode can also replace practice names on the lock screen with "A friend practiced".
