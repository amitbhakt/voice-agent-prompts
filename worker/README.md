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
