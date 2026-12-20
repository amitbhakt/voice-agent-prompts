# Global Stats & Telemetry Worker (Cloudflare Worker + D1)

Live endpoint: **`https://voice-agent-prompts-stats.yashubhakt.workers.dev`**

Powers global download counts, unique copier deduplication, upvotes/downvotes, and anonymous telemetry (page views, agent views, platform tabs, searches, countries) with **Cloudflare Workers Observability + D1**.

## Deploy

```bash
cd worker
npm install
npx cf workers types
npx cf deploy
```

Database schema (`schema.sql`) is already applied to D1 `voice-agent-prompts-stats` (`fc32d22e-0170-4f07-a1f5-39be42160eca`).

## Endpoints

- `GET /health` — Health check
- `GET /stats` — All agent counts (`downloads`, `unique_copies`, `upvotes`, `downvotes`)
- `GET /analytics` — Aggregate telemetry summary (visitors, views, copies, top platforms, top searches, countries, event totals)
- `POST /event` — Record anonymous event (`page_view`, `agent_view`, `platform_tab`, `search`, `copy`, `download`, `vote`, `submit_open`, `submit_sent`, `block_copy`, `share_click`)
- `POST /stats/:agentId/download` — Atomically increment total `downloads` + deduplicate `unique_copies` per `client_id`
- `POST /stats/:agentId/vote` — Body `{ "voter_id": "...", "vote": "up" | "down" | null }` (idempotent per voter)

- `GET /auth/login?origin=<site origin>` — Starts GitHub sign-in in a popup (origin must be in `ALLOWED_ORIGIN`)
- `GET /auth/callback` — GitHub redirect target; sends the user's token back to the site via `postMessage` and closes. Tokens are never stored
- `POST /submit` — Body is the submit-form fields plus `"license": true`, with `Authorization: Bearer <user token>`. Creates the prompt-submission issue under the user's own GitHub account (max 5 per IP per 10 min)

## GitHub sign-in setup

Uses a GitHub App (client ID in `cloudflare.config.ts`). In the App settings:

- **Callback URL:** `https://voice-agent-prompts-stats.yashubhakt.workers.dev/auth/callback`
- **Repository permissions → Issues:** Read and write
- **Install the App** on `amitbhakt/voice-agent-prompts`

Store the client secret once:

```bash
npx cf workers secrets update GITHUB_CLIENT_SECRET --worker voice-agent-prompts-stats --text "<secret>"
```
