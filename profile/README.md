# Aswincloud

**Developer tooling · Performance profiling · Modern web applications**

[![Website](https://img.shields.io/badge/Website-aswincloud.com-2ea44f?logo=googlechrome&logoColor=white)](https://aswincloud.com)
[![GitHub](https://img.shields.io/badge/GitHub-Aswincloud-181717?logo=github&logoColor=white)](https://github.com/Aswincloud)
[![Made in India](https://img.shields.io/badge/Made%20in-India-FF9933?labelColor=138808&color=FF9933)](https://aswincloud.com)

---

## 🌟 Featured Projects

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

## ⚙️ Engineering practices

This organization is run to professional standards — every repository is governed automatically, with policy defined once and continuously reconciled.

[![Governance](https://img.shields.io/badge/Governance-100%25%20automated-2f6feb)](https://github.com/Aswincloud/.github)
[![Policy](https://img.shields.io/badge/Policy-self--healing-1a7f4b)](https://github.com/Aswincloud/.github)
[![CI](https://img.shields.io/badge/Workflows-actionlint%20gated-6b4fbb?logo=githubactions&logoColor=white)](https://github.com/Aswincloud/.github)
[![Edge](https://img.shields.io/badge/Deploy-Cloudflare%20edge-F38020?logo=cloudflare&logoColor=white)](https://workers.cloudflare.com/)

- **Uniform governance** — every public repository shares one policy baseline: required reviews, code-owner review, protected branches, and resolved conversations before merge.
- **Self-healing** — a scheduled reconciler keeps every repository in policy and brings new repositories into compliance automatically, so nothing drifts.
- **Single source of truth** — shared, reusable workflows are defined once in [`.github`](https://github.com/Aswincloud/.github) and consumed everywhere; no duplication.
- **Quality-gated CI** — workflows are linted and pinned before they merge; automation runs least-privilege.
- **Serverless & edge-native** — projects deploy to Cloudflare Workers & Pages with D1, KV, and Durable Objects, globally distributed and running within free-tier limits.

---

## 📬 Contact

For questions or contributions, open an issue in the relevant repository.
