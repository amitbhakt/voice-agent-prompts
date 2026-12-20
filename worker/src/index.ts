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

function corsHeaders(env: Env, origin: string | null): Headers {
  const allowed = env.ALLOWED_ORIGIN || "*";
  const allowOrigin =
    allowed === "*" ? "*" : origin && origin === allowed ? origin : allowed;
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

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(env, origin) });
    }

    try {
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

      // POST /stats/:agentId/download -> atomic increment + optional unique client dedupe
      const downloadMatch = url.pathname.match(/^\/stats\/([^/]+)\/download$/);
      if (request.method === "POST" && downloadMatch) {
        const agentId = decodeURIComponent(downloadMatch[1]);
        if (!AGENT_ID_RE.test(agentId)) {
          return json({ error: "Invalid agent_id" }, env, origin, 400);
        }
        let clientId = "";
        try {
          const body = (await request.json()) as { client_id?: string };
          clientId = String(body.client_id ?? "");
        } catch {
          // Empty body is fine (total download count still increments).
        }
        const stmts: D1PreparedStatement[] = [];
        if (VOTER_ID_RE.test(clientId)) {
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
        await env.DB.batch(stmts);
        const counts = await getAgentCounts(env.DB, agentId);
        return json(counts, env, origin);
      }

      // POST /stats/:agentId/vote -> idempotent per voter_id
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
        await env.DB.batch(stmts);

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
