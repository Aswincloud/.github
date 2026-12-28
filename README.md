<div align="center">

# Aswincloud · `.github`

**The org's control plane:** shared workflows, org-wide automation, community-health defaults, and the public profile.

[![Tests](https://github.com/Aswincloud/.github/actions/workflows/tests.yml/badge.svg)](https://github.com/Aswincloud/.github/actions/workflows/tests.yml)
[![actionlint](https://github.com/Aswincloud/.github/actions/workflows/actionlint.yml/badge.svg)](https://github.com/Aswincloud/.github/actions/workflows/actionlint.yml)
[![Site probe](https://github.com/Aswincloud/.github/actions/workflows/site-probe.yml/badge.svg)](https://github.com/Aswincloud/.github/actions/workflows/site-probe.yml)
[![Baseline reconcile](https://github.com/Aswincloud/.github/actions/workflows/reconcile-rulesets.yml/badge.svg)](https://github.com/Aswincloud/.github/actions/workflows/reconcile-rulesets.yml)

[🌐 aswincloud.com](https://aswincloud.com) · [🟢 Status](https://status.aswincloud.com) · [📝 Blog](https://blog.aswincloud.com) · [🔒 Security policy](SECURITY.md) · [🤝 Contributing](CONTRIBUTING.md)

</div>

---

## 🗂️ Projects

<!-- REPOS_START -->
**26 public projects** across 6 areas · ⭐ 16 stars · refreshed daily by [`update-readme`](https://github.com/Aswincloud/.github/actions/workflows/update-readme.yml)

### ⚡ Tenstorrent performance tooling

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**ttperf**](https://github.com/Aswincloud/ttperf) · [🌐 live](https://ttperf.aswincloud.com) | A streamlined CLI tool for profiling Tenstorrent's TT-Metal tests and extracting device kernel performance metrics | Python | ⭐ 5 |
| [**ttnn-performance-dashboard**](https://github.com/Aswincloud/ttnn-performance-dashboard) · [🌐 live](https://ttnn-eltwise-performance.aswincloud.com) | Day-by-day performance tracking dashboard for Tenstorrent TT-Metal TTNN eltwise operations. | JavaScript | ⭐ 2 |
| [**ttnn-ops-coverage**](https://github.com/Aswincloud/ttnn-ops-coverage) · [🌐 live](https://ttnn-ops-coverage.aswincloud.com) | Interactive zero-dependency dashboard for the TTNN (Tenstorrent) op test matrix — every op across dtype × layout × memory, with per-config PCC/ULP accuracy and run-to-run diffs. Deploys to Cloudflare Workers. | JavaScript |  |
| [**ttnn-web-calculator**](https://github.com/Aswincloud/ttnn-web-calculator) | Web app to test and visualize 150+ Tenstorrent TTNN operations in real time, with PyTorch comparison | HTML |  |

### ☁️ Products on Cloudflare

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**3d_printing**](https://github.com/Aswincloud/3d_printing) · [🌐 live](https://3d-prints.aswincloud.com) | Custom 3D printing shop — Cloudflare Worker + D1, Razorpay checkout, customer accounts, coupons, and quotations answered with a payment link. | JavaScript |  |
| [**chat**](https://github.com/Aswincloud/chat) · [🌐 live](https://chat.aswincloud.com) | Full-viewport iframe wrapper hosting the self-hosted Chatwoot widget at chat.aswincloud.com | JavaScript |  |
| [**flaredesk**](https://github.com/Aswincloud/flaredesk) · [🌐 live](https://flaredesk.aswincloud.com) | Open-source helpdesk and ticketing that runs entirely on Cloudflare Workers: D1, R2, Durable Objects and Email Workers. Self-host with one click. | TypeScript | ⭐ 2 |
| [**invoicer**](https://github.com/Aswincloud/invoicer) | Create, preview, download and email professional invoices. Cloudflare Pages + Functions + D1. | JavaScript |  |
| [**shiptrack**](https://github.com/Aswincloud/shiptrack) · [🌐 live](https://shiptrack.aswincloud.com) | Free shipment tracking for Indian couriers, with email and WhatsApp alerts. Use it at shiptrack.aswincloud.com, or self-host it (Next.js + TypeScript on Cloudflare). | TypeScript | ⭐ 4 |
| [**status-page**](https://github.com/Aswincloud/status-page) · [🌐 live](https://status.aswincloud.com) | 🟢 Self-hosted, BetterStack-style live status page for a home network — Cloudflare Worker + D1 + a Docker prober, with email & Slack alerts. Runs on the free tier. | TypeScript |  |

### 🛡️ Security & identity

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**auth**](https://github.com/Aswincloud/auth) | Shared, framework-agnostic auth primitives for Cloudflare Workers sites — signed sessions, HMAC tokens, PBKDF2 passwords, owner allowlists, OAuth — plus an optional React login UI. Published as @aswincloud/auth. | TypeScript |  |
| [**gh-org-guard**](https://github.com/Aswincloud/gh-org-guard) | Self-healing GitHub org governance: reconcile branch protection, merge queue, reviews & secret-hygiene across every repo — one weekly workflow. Reference implementation. | Python | ⭐ 1 |
| [**keys**](https://github.com/Aswincloud/keys) | SSH public keys served from a Cloudflare Worker at keys.aswincloud.com | Shell |  |
| [**pr-sentinel**](https://github.com/Aswincloud/pr-sentinel) | Alerts Slack when a PR or push in the org looks like an attack (rules + Workers AI) | TypeScript |  |
| [**token-broker**](https://github.com/Aswincloud/token-broker) | Short-lived, scoped GitHub App tokens for Actions via OIDC, so the App key never lives in GitHub | TypeScript |  |

### 🛠️ Developer tools

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**ghadiff**](https://github.com/Aswincloud/ghadiff) | Python CLI to compare two GitHub Actions workflow runs — timing, status, and job/step-level diffs with text, JSON, Markdown, and HTML output | Python |  |
| [**pr-review-checker**](https://github.com/Aswincloud/pr-review-checker) · [🌐 live](https://pr-reviewer.aswincloud.com) | Web app that analyzes GitHub PRs against CODEOWNERS to compute minimum required approvals, with AI-powered approval predictions from team history | JavaScript | ⭐ 1 |

### 🤖 Bots & assistants

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**whatsapp_bot**](https://github.com/Aswincloud/whatsapp_bot) | WhatsApp AI assistant bot powered by Claude — conversational AI for everyday use | Python |  |
| [**AiBuddy**](https://github.com/Aswincloud/AiBuddy) | AI-powered chatbot for Microsoft Teams — brings conversational AI into team channels and group chats | Python |  |
| [**ig-voice-reply**](https://github.com/Aswincloud/ig-voice-reply) | Voice-note auto-replies to one Instagram sender: Meta webhook → ElevenLabs → WAV → Graph API, on Cloudflare Workers | TypeScript |  |
| [**tg-torrent**](https://github.com/Aswincloud/tg-torrent) | Telegram bot to remotely add torrents to qBittorrent via magnet links or .torrent files | Python |  |
| [**word-game-bot**](https://github.com/Aswincloud/word-game-bot) | Telegram word chain game bot (aiogram v3). Fork of jonowo/on9wordchainbot with DB-backed admin & group authorization. | Python |  |

### 🧰 Personal & shop tools

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**portfolio**](https://github.com/Aswincloud/portfolio) | Professional portfolio website built with React, Vite, and Tailwind CSS | JavaScript | ⭐ 1 |
| [**awb**](https://github.com/Aswincloud/awb) | Pack Check scanner + Amazon/Flipkart label PDF to 4x6 thermal converter | Python |  |
| [**blog**](https://github.com/Aswincloud/blog) | blog.aswincloud.com - homelab & home automation | JavaScript |  |
| [**resume**](https://github.com/Aswincloud/resume) · [🌐 live](https://resume.aswincloud.com) | Aswin — Software Engineer. Resume built from HTML/CSS, auto-rendered to PDF. | HTML |  |

<details><summary>🗄️ Archived (2)</summary>

| Project | What it does | Stack | Stars |
|---|---|---|:-:|
| [**cheap-domain**](https://github.com/Aswincloud/cheap-domain) | Get a custom subdomain under aswincloud.com for just ₹20/month | – |  |
| [**slack-join**](https://github.com/Aswincloud/slack-join) | – | JavaScript |  |

</details>
<!-- REPOS_END -->

---

## 🧭 What lives in this repo

| Path | Purpose |
|---|---|
| [`profile/README.md`](profile/README.md) | The org profile shown at [github.com/Aswincloud](https://github.com/Aswincloud) |
| [`.github/workflows/`](.github/workflows) | Reusable workflows every repo calls, plus the org-wide scheduled jobs |
| [`.github/reconcile_rulesets.py`](.github/reconcile_rulesets.py) | Keeps every public repo on the governance baseline |
| [`.github/templates/`](.github/templates) | Files the reconciler adds to new repos (CODEOWNERS, workflow callers, Dependabot config) |
| [`scripts/`](scripts) | Automation behind the scheduled jobs: README refresh, site probe, board sync |
| [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md) · [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Defaults GitHub applies to every repo that doesn't have its own |

## ♻️ Reusable workflows

Defined once here, called from each repository through a thin caller.

| Workflow | Called as | What it does |
|---|---|---|
| [`auto-approve.yml`](.github/workflows/auto-approve.yml) | pinned to the `v1.0.0` release commit (full SHA, tag in a comment) | Approves PRs from members of `@Aswincloud/admins` so a solo owner is never deadlocked by required reviews. It only approves; it never merges. |
| [`dependabot-merge.yml`](.github/workflows/dependabot-merge.yml) | `@main` (the token broker trusts only `main`) | Merges Dependabot's patch and minor updates once every check, including Socket.dev, has passed. Majors wait for a human. |
| [`private-repo-scan.yml`](.github/workflows/private-repo-scan.yml) | pinned to a commit | gitleaks, zizmor, Semgrep and OSV-Scanner for private repos, on GitHub-hosted runners or the org's self-hosted pool |

A new release of `auto-approve.yml` is a `vX.Y.Z` tag on `main` (only admins can create `v*` tags). Callers pin that tag's commit SHA, and Dependabot opens the bump PRs in every caller.

## 🤖 Org automation

| Workflow | Runs | What it does |
|---|---|---|
| [`reconcile-rulesets.yml`](.github/workflows/reconcile-rulesets.yml) | Mondays 06:17 UTC | Reasserts the governance baseline (rulesets, CODEOWNERS, callers) on every public repo |
| [`security-sweep.yml`](.github/workflows/security-sweep.yml) | Mondays 06:17 UTC | Audits secret scanning and push protection; opens a tracking issue for gaps |
| [`site-probe.yml`](.github/workflows/site-probe.yml) | every 15 min | Checks every hosted site is serving and emails on state changes ([how it works](docs/site-probe.md)) |
| [`sync-pr-review-board.yml`](.github/workflows/sync-pr-review-board.yml) | every 30 min | Mirrors every open PR in the org onto the PR Review Queue board |
| [`sync-security-triage.yml`](.github/workflows/sync-security-triage.yml) | every 6 h | Mirrors open security alerts onto the Security Triage board |
| [`update-readme.yml`](.github/workflows/update-readme.yml) | daily 03:00 UTC | Regenerates the project list above and on the org profile |

## 🔐 How the org is secured

- **One baseline on every active public repo:** no force-pushes or branch deletion, PRs with resolved conversations, the merge queue and a passing Socket.dev check. Repos with an auto-approver and CODEOWNERS also require code-owner review; `keys`, `gh-org-guard`, `invoicer` and `flaredesk` are deliberately kept at the baseline only. The reconciler reapplies all of this weekly, so it can't drift. Private repos (rulesets need a paid plan) and archived, fork or template repos are outside it.
- **Locked-down Actions:** every action must be pinned to a full commit SHA (org policy), the default `GITHUB_TOKEN` is read-only, and outside contributors' fork PRs wait for approval before any workflow runs.
- **Few long-lived keys:** [token-broker](https://github.com/Aswincloud/token-broker) mints short-lived, narrowly scoped App tokens over OIDC, only for the workflows its policy names.
- **Watched in real time:** [pr-sentinel](https://github.com/Aswincloud/pr-sentinel) inspects every push, PR and org event and alerts on attack patterns.

Found a vulnerability? See [SECURITY.md](SECURITY.md).

## 📬 Contact

Questions or ideas? Open an issue in the relevant repository.
