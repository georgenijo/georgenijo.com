# George Nijo — I build and ship real software, unusually fast

Software engineer in Boston. Snapshot 2026-12-06 (UTC).

I design and ship complete products across macOS, iOS, web, smart-home hardware, and private cloud infrastructure — using my own AI-assisted engineering workflow so one builder can execute at the pace of a full team.

The [homepage](https://georgenijo.com/) is a founder-friendly solo pitch deck of what I build and how fast I ship. The previous software-factory manifesto is preserved at [factory.html](https://georgenijo.com/factory.html), the printable resume at [dossier.html](https://georgenijo.com/dossier.html), the live AI telemetry at [burn.html](https://georgenijo.com/burn.html), and the interactive terminal edition at [terminal.html](https://georgenijo.com/terminal.html).

## By the numbers (2026 through December 6)

| Metric | Value | Scope |
|---|---:|---|
| Shipped apps & systems | 15+ | Original products across macOS, iOS, web, IoT, and private cloud. |
| Murmur GitHub releases | 168 | Latest v0.71.0 published 2026-12-06; 3,003 commits. |
| Pull requests opened in 2026 | 1,783 | Up from 3 in 2025, across 22 active repositories (94 owned). |
| Clean GitHub contributions in 2026 | 11,012 | Commits, PRs, reviews, and issues; 13,094 automated Lab snapshot commits excluded. |
| Monthly contribution rate | 99× | Feb–Nov 2026 completed-month average (1,060.7/mo) vs. 2025 average (10.75/mo). |
| AI tokens logged in Fleet Warehouse | 62.5B | 62,463,936,369 tokens across 449,838 calls and 11,196 sessions on 5 machines. |
| Orchestrated subagents | 4,072 | Across 4,904 orchestration threads indexed in ClickHouse. |

## Six flagship projects

1. **Murmur** (`murmur-app`) — Local, offline voice-to-text dictation for macOS running Whisper on the Apple Silicon Metal GPU. Hold a key, speak, let go. Rust + Tauri 2 + React/TypeScript. 168 releases (`v0.71.0`), 3,003 commits. Public: [github.com/georgenijo/murmur-app](https://github.com/georgenijo/murmur-app).
2. **Home Vision** (`home-vision`) — Live 3D apartment presence map fusing two pose-estimation cameras, LD2410 mmWave radars, ESP32 Wi-Fi sensing, Bluetooth, and a custom SwiftUI iOS TestFlight check-in app to drive automated lighting and score model accuracy. 426 commits. Private home system.
3. **Whoop Health Hub + AI Coach** (`whoop-dashboard`) — Multi-tenant Next.js 16 web app and native SwiftUI iOS client sharing one API with Sign in with Apple, live Whoop webhooks, Apple HealthKit sync, and an AI coach authoring recovery-aware workout plans. 562 commits. Public: [github.com/georgenijo/whoop-dashboard](https://github.com/georgenijo/whoop-dashboard).
4. **Volta** (`volta`) — Native SwiftUI iOS Tesla analytics app and home-screen widgets backed by a private self-hosted TeslaMate Postgres + Bun/Hono API over Tailscale with zero third-party location tracking. Public: [github.com/georgenijo/volta](https://github.com/georgenijo/volta).
5. **St. Basil's Boston** (`St-Basils-Rebuild`) — Live production rebuild of [stbasilsboston.org](https://stbasilsboston.org): public site, recurring events/ICS/RSVP, member portal, admin dashboard, Sanity CMS, Supabase Postgres + Auth, and Resend email broadcasts. 350 commits. Public repo, live site.
6. **Family Host** (`family-host`) — Personal invite-only Vercel + persistent browser coding workspaces + managed PostgreSQL with verified restore testing on owned hardware. Python stdlib + Node CLI + Docker, ~88k lines, 456 commits. Private cloud.

## Clean contributions per month (2025–2026)

| Month | Contributions |
|---|---:|
| 2025-01 | 0 |
| 2025-02 | 0 |
| 2025-03 | 27 |
| 2025-04 | 0 |
| 2025-05 | 0 |
| 2025-06 | 0 |
| 2025-07 | 46 |
| 2025-08 | 1 |
| 2025-09 | 31 |
| 2025-10 | 6 |
| 2025-11 | 10 |
| 2025-12 | 8 |
| 2026-01 | 34 |
| 2026-02 | 230 |
| 2026-03 | 578 |
| 2026-04 | 460 |
| 2026-05 | 633 |
| 2026-06 | 1,177 |
| 2026-07 | 1,338 |
| 2026-08 | 1,143 |
| 2026-09 | 1,027 |
| 2026-10 | 1,331 |
| 2026-11 | 2,690 |
| 2026-12 | 371 (partial) |

## How I ship this fast

1. **One human architect, parallel AI tracks** — Features are broken into isolated workstreams and fanned out across specialized models running on a 5-machine Tailscale mesh.
2. **Independent cross-model review** — Non-trivial changes written by one model family are reviewed blind by a different model family before merging.
3. **Verified against real builds** — Headless browsers, native simulators, and live hardware telemetry verify shipped features end-to-end.

## Where to look next

- [Solo pitch homepage](https://georgenijo.com/)
- [Software Factory manifesto (archived homepage)](https://georgenijo.com/factory.html)
- [All projects](https://georgenijo.com/projects.md)
- [Burn log](https://georgenijo.com/burn.html)
- [Paper dossier](https://georgenijo.com/dossier.html)
- [Contact](https://georgenijo.com/contact.md)
