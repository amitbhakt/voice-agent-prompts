interface Env {
  DB: D1Database;
  ALLOWED_ORIGIN?: string;
}

interface StatsRow {
  agent_id: string;
  downloads: number;
  unique_copies: number;
  upvotes: number;
  downvotes: number;
}

const AGENT_ID_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const VOTER_ID_RE = /^[A-Za-z0-9_-]{8,128}$/;
const ALLOWED_EVENTS = new Set([
  "page_view",
  "agent_view",
  "platform_tab",
  "search",
  "copy",
  "download",
  "vote",
  "submit_open",
  "submit_sent",
  "block_copy",
  "share_click",
]);
const ALLOWED_PLATFORMS = new Set([
  "markdown",
  "dograh",
  "vapi",
  "retell",
  "retell_evals",
  "livekit",
  "pipecat",
]);

function corsHeaders(env: Env, origin: string | null): Headers {
  const allowed = env.ALLOWED_ORIGIN || "*";
  const allowedList = allowed.split(",").map((s) => s.trim());
  const allowOrigin =
    allowed === "*"
      ? "*"
      : origin && allowedList.includes(origin)
        ? origin
        : allowedList[0];
  return new Headers({
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  });
}

function json(data: unknown, env: Env, origin: string | null, status = 200): Response {
  const headers = corsHeaders(env, origin);
  headers.set("Content-Type", "application/json");
  return new Response(JSON.stringify(data), { status, headers });
}

function logEvent(fields: Record<string, unknown>) {
  console.log(JSON.stringify(fields));
}

async function getAgentCounts(db: D1Database, agentId: string) {
  const row = await db
    .prepare(
      "SELECT downloads, unique_copies, upvotes, downvotes FROM agent_stats WHERE agent_id = ?"
    )
    .bind(agentId)
    .first<{
      downloads: number;
      unique_copies: number;
      upvotes: number;
      downvotes: number;
    }>();
  return row ?? { downloads: 0, unique_copies: 0, upvotes: 0, downvotes: 0 };
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin");
    const country = (request as Request & { cf?: { country?: string } }).cf?.country ?? null;

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(env, origin) });
    }

    try {
      // GET /health
      if (request.method === "GET" && url.pathname === "/health") {
        return json({ ok: true }, env, origin);
      }

      // GET /stats -> all agent counters
      if (request.method === "GET" && url.pathname === "/stats") {
        const { results } = await env.DB.prepare(
          "SELECT agent_id, downloads, unique_copies, upvotes, downvotes FROM agent_stats"
        ).all<StatsRow>();
        const stats: Record<
          string,
          { downloads: number; unique_copies: number; upvotes: number; downvotes: number }
        > = {};
        for (const row of results) {
          stats[row.agent_id] = {
            downloads: row.downloads,
            unique_copies: row.unique_copies,
            upvotes: row.upvotes,
            downvotes: row.downvotes,
          };
        }
        return json({ stats }, env, origin);
      }

      // POST /event -> lightweight anonymous telemetry event
      if (request.method === "POST" && url.pathname === "/event") {
        const payload = (await request.json()) as {
          event_type?: string;
          agent_id?: string | null;
          platform?: string | null;
          search_query?: string | null;
          client_id?: string | null;
          meta?: Record<string, unknown> | null;
        };
        const eventType = String(payload.event_type ?? "");
        if (!ALLOWED_EVENTS.has(eventType)) {
          return json({ error: "Invalid event_type" }, env, origin, 400);
        }
        const agentId =
          payload.agent_id && AGENT_ID_RE.test(payload.agent_id) ? payload.agent_id : null;
        const platform =
          payload.platform && ALLOWED_PLATFORMS.has(payload.platform) ? payload.platform : null;
        const searchQuery =
          payload.search_query && typeof payload.search_query === "string"
            ? payload.search_query.trim().slice(0, 80)
            : null;
        const clientId =
          payload.client_id && VOTER_ID_RE.test(payload.client_id) ? payload.client_id : null;
        const metaJson =
          payload.meta && typeof payload.meta === "object"
            ? JSON.stringify(payload.meta).slice(0, 512)
            : null;

        await env.DB.prepare(
          `INSERT INTO telemetry_events
             (event_type, agent_id, platform, search_query, country, client_id, meta_json)
           VALUES (?, ?, ?, ?, ?, ?, ?)`
        )
          .bind(eventType, agentId, platform, searchQuery, country, clientId, metaJson)
          .run();

        logEvent({
          event: "telemetry",
          event_type: eventType,
          agent_id: agentId,
          platform,
          country,
        });
        return json({ ok: true }, env, origin);
      }

      // GET /analytics -> public aggregate summary (no raw client IDs exposed)
      if (request.method === "GET" && url.pathname === "/analytics") {
        const [totals, byAgent, byPlatform, topSearches, byCountry, eventCounts] =
          await env.DB.batch([
            env.DB.prepare(
              `SELECT
                 (SELECT COUNT(*) FROM telemetry_events WHERE event_type = 'page_view') AS page_views,
                 (SELECT COUNT(DISTINCT client_id) FROM telemetry_events WHERE client_id IS NOT NULL) AS unique_visitors,
                 (SELECT COALESCE(SUM(downloads), 0) FROM agent_stats) AS total_copies_downloads,
                 (SELECT COUNT(DISTINCT client_id) FROM agent_copies) AS unique_copiers,
                 (SELECT COALESCE(SUM(upvotes), 0) FROM agent_stats) AS total_upvotes,
                 (SELECT COALESCE(SUM(downvotes), 0) FROM agent_stats) AS total_downvotes`
            ),
            env.DB.prepare(
              `SELECT
                 s.agent_id,
                 s.downloads,
                 s.unique_copies,
                 s.upvotes,
                 s.downvotes,
                 COALESCE((SELECT COUNT(*) FROM telemetry_events e WHERE e.agent_id = s.agent_id AND e.event_type = 'agent_view'), 0) AS views
               FROM agent_stats s
               ORDER BY s.downloads DESC, s.upvotes DESC`
            ),
            env.DB.prepare(
              `SELECT platform, COUNT(*) AS count
               FROM telemetry_events
               WHERE platform IS NOT NULL AND event_type IN ('platform_tab', 'copy', 'download')
               GROUP BY platform
               ORDER BY count DESC`
            ),
            env.DB.prepare(
              `SELECT LOWER(search_query) AS query, COUNT(*) AS count
               FROM telemetry_events
               WHERE event_type = 'search' AND search_query IS NOT NULL AND search_query != ''
               GROUP BY LOWER(search_query)
               ORDER BY count DESC
               LIMIT 20`
            ),
            env.DB.prepare(
              `SELECT country, COUNT(*) AS count
               FROM telemetry_events
               WHERE event_type = 'page_view' AND country IS NOT NULL
               GROUP BY country
               ORDER BY count DESC
               LIMIT 20`
            ),
            env.DB.prepare(
              `SELECT event_type, COUNT(*) AS count
               FROM telemetry_events
               GROUP BY event_type
               ORDER BY count DESC`
            ),
          ]);

        return json(
          {
            totals: totals.results[0] ?? {},
            agents: byAgent.results,
            platforms: byPlatform.results,
            top_searches: topSearches.results,
            countries: byCountry.results,
            events: eventCounts.results,
          },
          env,
          origin
        );
      }

      // POST /stats/:agentId/download -> atomic increment + unique client dedupe + telemetry
      const downloadMatch = url.pathname.match(/^\/stats\/([^/]+)\/download$/);
      if (request.method === "POST" && downloadMatch) {
        const agentId = decodeURIComponent(downloadMatch[1]);
        if (!AGENT_ID_RE.test(agentId)) {
          return json({ error: "Invalid agent_id" }, env, origin, 400);
        }
        let clientId = "";
        let action = "download";
        let platform: string | null = null;
        try {
          const body = (await request.json()) as {
            client_id?: string;
            action?: string;
            platform?: string;
          };
          clientId = String(body.client_id ?? "");
          if (body.action === "copy" || body.action === "download") action = body.action;
          if (body.platform && ALLOWED_PLATFORMS.has(body.platform)) platform = body.platform;
        } catch {
          // Empty body is fine (total download count still increments).
        }
        const stmts: D1PreparedStatement[] = [];
        const validClient = VOTER_ID_RE.test(clientId);
        if (validClient) {
          stmts.push(
            env.DB.prepare(
              `INSERT OR IGNORE INTO agent_copies (agent_id, client_id, first_copied_at)
               VALUES (?, ?, datetime('now'))`
            ).bind(agentId, clientId)
          );
        }
        stmts.push(
          env.DB.prepare(
            `INSERT INTO agent_stats (agent_id, downloads, unique_copies, updated_at)
             VALUES (
               ?,
               1,
               (SELECT COUNT(*) FROM agent_copies WHERE agent_id = ?),
               datetime('now')
             )
             ON CONFLICT(agent_id) DO UPDATE SET
               downloads = downloads + 1,
               unique_copies = (SELECT COUNT(*) FROM agent_copies WHERE agent_id = ?),
               updated_at = datetime('now')`
          ).bind(agentId, agentId, agentId)
        );
        stmts.push(
          env.DB.prepare(
            `INSERT INTO telemetry_events (event_type, agent_id, platform, country, client_id)
             VALUES (?, ?, ?, ?, ?)`
          ).bind(action, agentId, platform, country, validClient ? clientId : null)
        );
        await env.DB.batch(stmts);
        logEvent({ event: action, agent_id: agentId, platform, country });
        const counts = await getAgentCounts(env.DB, agentId);
        return json(counts, env, origin);
      }

      // POST /stats/:agentId/vote -> idempotent per voter_id + telemetry
      const voteMatch = url.pathname.match(/^\/stats\/([^/]+)\/vote$/);
      if (request.method === "POST" && voteMatch) {
        const agentId = decodeURIComponent(voteMatch[1]);
        if (!AGENT_ID_RE.test(agentId)) {
          return json({ error: "Invalid agent_id" }, env, origin, 400);
        }
        const payload = (await request.json()) as {
          voter_id?: string;
          vote?: "up" | "down" | null;
        };
        const voterId = String(payload.voter_id ?? "");
        const vote = payload.vote ?? null;
        if (!VOTER_ID_RE.test(voterId)) {
          return json({ error: "Invalid voter_id" }, env, origin, 400);
        }
        if (vote !== null && vote !== "up" && vote !== "down") {
          return json({ error: "Invalid vote value" }, env, origin, 400);
        }

        const stmts: D1PreparedStatement[] = [];
        if (vote === null) {
          stmts.push(
            env.DB.prepare("DELETE FROM agent_votes WHERE agent_id = ? AND voter_id = ?").bind(
              agentId,
              voterId
            )
          );
        } else {
          stmts.push(
            env.DB.prepare(
              `INSERT INTO agent_votes (agent_id, voter_id, vote, updated_at)
               VALUES (?, ?, ?, datetime('now'))
               ON CONFLICT(agent_id, voter_id) DO UPDATE SET
                 vote = excluded.vote,
                 updated_at = datetime('now')`
            ).bind(agentId, voterId, vote)
          );
        }
        stmts.push(
          env.DB.prepare(
            `INSERT INTO agent_stats (agent_id, upvotes, downvotes, updated_at)
             VALUES (
               ?,
               (SELECT COUNT(*) FROM agent_votes WHERE agent_id = ? AND vote = 'up'),
               (SELECT COUNT(*) FROM agent_votes WHERE agent_id = ? AND vote = 'down'),
               datetime('now')
             )
             ON CONFLICT(agent_id) DO UPDATE SET
               upvotes = (SELECT COUNT(*) FROM agent_votes WHERE agent_id = ? AND vote = 'up'),
               downvotes = (SELECT COUNT(*) FROM agent_votes WHERE agent_id = ? AND vote = 'down'),
               updated_at = datetime('now')`
          ).bind(agentId, agentId, agentId, agentId, agentId)
        );
        stmts.push(
          env.DB.prepare(
            `INSERT INTO telemetry_events (event_type, agent_id, country, client_id, meta_json)
             VALUES ('vote', ?, ?, ?, ?)`
          ).bind(agentId, country, voterId, JSON.stringify({ vote }))
        );
        await env.DB.batch(stmts);
        logEvent({ event: "vote", agent_id: agentId, vote, country });

        const counts = await getAgentCounts(env.DB, agentId);
        return json(counts, env, origin);
      }

      return json({ error: "Not found" }, env, origin, 404);
    } catch (error) {
      console.error(
        JSON.stringify({
          level: "error",
          message: "stats_worker_error",
          path: url.pathname,
          error: error instanceof Error ? error.message : String(error),
        })
      );
      return json({ error: "Internal server error" }, env, origin, 500);
    }
  },
} satisfies ExportedHandler<Env>;
