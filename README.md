# SNOS Tools

<p align="center">
  **Telegram OSINT Toolkit**
  <br />
  A modular Telegram bot for OSINT, infrastructure reconnaissance and interactive security tools.
</p>

<p align="center">
  <a href="https://www.typescriptlang.org/"><img src="https://img.shields.io/badge/TypeScript-5.9-3178C6?style=for-the-badge&logo=typescript&logoColor=white" alt="TypeScript" /></a>
  <a href="https://nodejs.org/"><img src="https://img.shields.io/badge/Node.js-20-339933?style=for-the-badge&logo=nodedotjs&logoColor=white" alt="Node.js" /></a>
  <a href="https://pnpm.io/"><img src="https://img.shields.io/badge/pnpm-workspaces-F69220?style=for-the-badge&logo=pnpm&logoColor=white" alt="pnpm" /></a>
  <a href="https://telegraf.js.org/"><img src="https://img.shields.io/badge/Telegraf-4-2CA5E0?style=for-the-badge&logo=telegram&logoColor=white" alt="Telegraf" /></a>
  <a href="https://expressjs.com/"><img src="https://img.shields.io/badge/Express-5-000000?style=for-the-badge&logo=express&logoColor=white" alt="Express" /></a>
  <a href="https://orm.drizzle.team/"><img src="https://img.shields.io/badge/Drizzle_ORM-0.45-C5F74F?style=for-the-badge&logo=drizzle&logoColor=black" alt="Drizzle ORM" /></a>
  <a href="https://www.postgresql.org/"><img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" /></a>
  <a href="https://react.dev/"><img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React" /></a>
  <a href="https://vite.dev/"><img src="https://img.shields.io/badge/Vite-7-646CFF?style=for-the-badge&logo=vite&logoColor=white" alt="Vite" /></a>
</p>

---

## Overview

SNOS Tools is a Telegram-based toolkit that brings together OSINT modules, network reconnaissance, external service integrations and user management.

The project is organized as a TypeScript monorepo. Its main application combines a Telegram bot with an Express HTTP server, shared validation and database packages, and a separate React-based mockup workspace.

The bot provides a single interface for working with different research modules, collecting results and generating reports.

## Features

### OSINT

Tools for collecting and analyzing information from public sources.

| Category | Capabilities |
| --- | --- |
| Identity | Username, full name and Telegram lookup |
| Email | Email search, platform enumeration, disposable email checks |
| Phone | Phone number lookup |
| IP address | GeoIP, ASN, reputation and network information |
| Domain | WHOIS, DNS, subdomains and reverse IP |
| Web analysis | URL scanning, ports, SSL, HTTP headers |
| Email security | SPF and DMARC checks |
| External services | Shodan, LeakCheck, HIBP |
| Cameras | Public camera discovery using available sources |

The results depend on the availability of external services and configured API keys.

### Reports

- Collect research results into a dossier.
- Generate HTML reports.
- Keep related findings together for further analysis.

### Local database search

The project includes a local data indexing and search module.

It supports:

- CSV and TXT files;
- automatic delimiter and column detection;
- extraction of email addresses, phone numbers, names, usernames and IP addresses;
- batch processing;
- in-memory search.

Telegram channels can be used as a source for indexed files. The index stores file metadata and Telegram file identifiers, while the actual records are loaded into memory.

### User management

The bot includes a user and subscription management system:

- subscription activation and expiration;
- granting, extending and revoking access;
- user profiles and statistics;
- XP and daily bonuses;
- leaderboard;
- administrative commands;
- audit logging.

### Interactive tools

The project also contains interactive security-themed modules grouped by category.

**Important:** some modules are simulations, not operational security tools. Features with names such as Brute Force, Cookie Stealer, Session Grabber and DDoS Simulator display simulated workflows and generate fictional results. They do not perform the attacks implied by their names.

## Tech stack

| Technology | Purpose |
| --- | --- |
| TypeScript | Application language |
| Node.js 20 | Runtime |
| pnpm Workspaces | Monorepo and dependency management |
| Telegraf 4 | Telegram Bot API |
| Express 5 | HTTP server and API routes |
| Drizzle ORM | Database access |
| PostgreSQL (`pg`) | Database driver |
| Zod | Runtime validation and schemas |
| Pino | Logging |
| React 19 | Mockup workspace |
| Vite 7 | Frontend development and build |
| TanStack Query | Client-side data fetching |

## Architecture

```text
SNOS Tools
│
├── artifacts/
│   ├── api-server/
│   │   └── src/
│   │       ├── bot/
│   │       │   ├── local-db/
│   │       │   ├── bot.ts
│   │       │   ├── osint.ts
│   │       │   ├── sherlock.ts
│   │       │   ├── cameras.ts
│   │       │   ├── report.ts
│   │       │   ├── snos.ts
│   │       │   ├── tools.ts
│   │       │   ├── store.ts
│   │       │   └── keyboards.ts
│   │       ├── routes/
│   │       ├── app.ts
│   │       └── index.ts
│   │
│   └── mockup-sandbox/
│       └── src/
│
├── lib/
│   ├── api-client-react/
│   ├── api-zod/
│   └── db/
│
├── scripts/
├── package.json
└── pnpm-workspace.yaml
```

### Main components

- `artifacts/api-server` — Telegram bot and Express server.
- `artifacts/api-server/src/bot` — bot handlers and application modules.
- `artifacts/api-server/src/bot/local-db` — local file parsing, indexing and search.
- `artifacts/mockup-sandbox` — separate React/Vite workspace.
- `lib/api-client-react` — shared React API client.
- `lib/api-zod` — shared Zod schemas.
- `lib/db` — database package and Drizzle schema.

## Getting started

### Requirements

- Node.js 20
- pnpm
- Telegram Bot Token

### 1. Clone the repository

```bash
git clone https://github.com/TEXNOLONG/bot-main.git
cd bot-main
```

### 2. Install dependencies

```bash
pnpm install
```

### 3. Configure environment variables

Copy the example configuration:

```bash
cp artifacts/api-server/.env.example artifacts/api-server/.env
```

Configure the values:

```env
PORT=3002

BOT_TOKEN=your_telegram_bot_token
ADMIN_IDS=your_telegram_id

DB_CHANNEL_ID=

WINDY_API_KEY=
LEAKCHECK_API_KEY=
SHODAN_API_KEY=
```

| Variable | Description |
| --- | --- |
| `PORT` | HTTP server port |
| `BOT_TOKEN` | Telegram bot token |
| `ADMIN_IDS` | Telegram IDs with administrator access |
| `DB_CHANNEL_ID` | Telegram channel used by the local database module |
| `WINDY_API_KEY` | Windy Webcams API key |
| `LEAKCHECK_API_KEY` | LeakCheck API key |
| `SHODAN_API_KEY` | Shodan API key |

Some integrations require their respective API keys. Leave optional keys empty if you do not use those integrations.

### 4. Start the application

```bash
pnpm --filter @workspace/api-server run dev
```

The API server starts on the configured port. The development command builds the server and starts the compiled application.

### 5. Type checking and build

Run TypeScript checks:

```bash
pnpm run typecheck
```

Build the workspace:

```bash
pnpm run build
```

## API

The server exposes a health-check endpoint:

```http
GET /api/healthz
```

Response:

```json
{
  "status": "ok"
}
```

## Security notes

- Use API keys only through environment variables.
- Do not commit `.env` files, Telegram session data or private datasets.
- Be careful when indexing personal or sensitive information.
- OSINT results should be verified against their original sources.
- Simulated tools must not be treated as real attack capabilities.
- Use the project and its integrations only for lawful purposes and with appropriate authorization.

## License

The root `package.json` declares the project as MIT-licensed. A `LICENSE` file should be included in the repository to distribute the license text.
