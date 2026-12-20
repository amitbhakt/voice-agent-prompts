# Global Stats Worker (Cloudflare Worker + D1)

Optional, free-tier API backing **global download counts and upvotes/downvotes** across all visitors on the static web gallery.

Without deploying this Worker, the gallery still works cleanly using per-browser `localStorage`.

## Setup (5 minutes)

```bash
cd worker
npx wrangler d1 create voice-agent-prompts-stats
# Copy the returned database_id into wrangler.jsonc

npx wrangler d1 execute voice-agent-prompts-stats --remote --file=schema.sql
npx wrangler types
npx wrangler deploy
```

Then set `STATS_API_URL` in `../site/app.js` to your deployed Worker URL (e.g. `https://voice-agent-prompts-stats.<subdomain>.workers.dev`).

## Endpoints

- `GET /stats` — All agent counts (`downloads`, `unique_copies`, `upvotes`, `downvotes`)
- `POST /stats/:agentId/download` — Atomically increment total `downloads`; optional `{ "client_id": "..." }` deduplicates `unique_copies` per anonymous user
- `POST /stats/:agentId/vote` — Body `{ "voter_id": "...", "vote": "up" | "down" | null }` (idempotent per voter)
