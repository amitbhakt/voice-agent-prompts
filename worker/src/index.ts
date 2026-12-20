interface Env {
  DB: D1Database;
  ALLOWED_ORIGIN?: string;
  GITHUB_CLIENT_ID?: string;
  GITHUB_CLIENT_SECRET?: string;
}

interface StatsRow {
  agent_id: string;
  downloads: number;
  unique_copies: number;
  upvotes: number;
  downvotes: number;
}

const AGENT_ID_RE = /^[a-z0-9]+(?:-[a-z0-9]+){0,12}$/;
const VOTER_ID_RE = /^[A-Za-z0-9_-]{8,128}$/;
const MAX_BODY_BYTES = 2048;
const CATALOG_URL = "https://voiceaiprompts.pages.dev/dist/catalog.json";
const CATALOG_TTL_MS = 5 * 60 * 1000;
const RATE_LIMIT_WINDOW_MS = 60 * 1000;
const RATE_LIMIT_MAX_WRITES = 60;
const MAX_RATE_KEYS = 5000;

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

let cachedAgentIds: { ids: Set<string>; expiresAt: number } | null = null;
const rateBuckets = new Map<string, { count: number; resetAt: number }>();

function getAllowedOrigins(env: Env): string[] {
  return (env.ALLOWED_ORIGIN || "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean);
}

function isOriginAllowed(env: Env, origin: string | null): boolean {
  if (!origin) return true; // Non-browser clients (e.g. curl health checks)
  const list = getAllowedOrigins(env);
  if (list.length === 0 || list.includes("*")) return true;
  return list.includes(origin);
}

function corsHeaders(env: Env, origin: string | null): Headers {
  const list = getAllowedOrigins(env);
  const allowOrigin =
    list.length === 0 || list.includes("*")
      ? "*"
      : origin && list.includes(origin)
        ? origin
        : list[0];
  return new Headers({
    "Access-Control-Allow-Origin": allowOrigin,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "X-Content-Type-Options": "nosniff",
    "Vary": "Origin",
  });
}

function json(
  data: unknown,
  env: Env,
  origin: string | null,
  status = 200,
  cacheControl = "no-store"
): Response {
  const headers = corsHeaders(env, origin);
  headers.set("Content-Type", "application/json");
  headers.set("Cache-Control", cacheControl);
  return new Response(JSON.stringify(data), { status, headers });
}

function logEvent(fields: Record<string, unknown>) {
  console.log(JSON.stringify(fields));
}

async function readJsonLimited(
  request: Request,
  maxBytes = MAX_BODY_BYTES
): Promise<{ ok: true; data: Record<string, unknown> } | { ok: false; status: number; error: string }> {
  const contentLen = Number(request.headers.get("Content-Length") || 0);
  if (contentLen > maxBytes) {
    return { ok: false, status: 413, error: "Payload too large" };
  }
  const text = await request.text();
  if (text.length > maxBytes) {
    return { ok: false, status: 413, error: "Payload too large" };
  }
  if (!text) return { ok: true, data: {} };
  try {
    const parsed = JSON.parse(text);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
      return { ok: false, status: 400, error: "Invalid JSON object" };
    }
    return { ok: true, data: parsed as Record<string, unknown> };
  } catch {
    return { ok: false, status: 400, error: "Invalid JSON" };
  }
}

async function isRateLimited(request: Request): Promise<boolean> {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(ip));
  const key = Array.from(new Uint8Array(digest).slice(0, 8))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
  const now = Date.now();
  const existing = rateBuckets.get(key);
  if (!existing || existing.resetAt <= now) {
    if (rateBuckets.size >= MAX_RATE_KEYS) {
      const oldest = rateBuckets.keys().next().value;
      if (oldest) rateBuckets.delete(oldest);
    }
    rateBuckets.set(key, { count: 1, resetAt: now + RATE_LIMIT_WINDOW_MS });
    return false;
  }
  existing.count += 1;
  return existing.count > RATE_LIMIT_MAX_WRITES;
}

async function isKnownAgentId(agentId: string): Promise<boolean> {
  if (!AGENT_ID_RE.test(agentId) || agentId.length > 80) return false;
  const now = Date.now();
  if (!cachedAgentIds || cachedAgentIds.expiresAt <= now) {
    try {
      const res = await fetch(CATALOG_URL, { cf: { cacheTtl: 300, cacheEverything: true } });
      if (res.ok) {
        const data = (await res.json()) as { agents?: Array<{ id?: string }> };
        const ids = new Set(
          (data.agents || []).map((a) => String(a.id || "")).filter((id) => AGENT_ID_RE.test(id))
        );
        if (ids.size > 0) {
          cachedAgentIds = { ids, expiresAt: now + CATALOG_TTL_MS };
        }
      }
    } catch {
      // Keep prior cache or fall back to regex validation if catalog fetch fails briefly.
    }
  }
  return cachedAgentIds ? cachedAgentIds.ids.has(agentId) : true;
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

// ---------------------------------------------------------------------------
// GitHub sign-in (OAuth popup) + on-page prompt submission.
// The issue is created with the submitter's own GitHub token, so it shows
// under their account. The worker never stores tokens.
// ---------------------------------------------------------------------------

const REPO_OWNER = "amitbhakt";
const REPO_NAME = "voice-agent-prompts";
const OAUTH_SCOPE = "public_repo";
const OAUTH_STATE_TTL_MS = 10 * 60 * 1000;
const MAX_SUBMIT_BYTES = 128 * 1024;
const SUBMIT_WINDOW_MS = 10 * 60 * 1000;
const SUBMIT_MAX_PER_WINDOW = 5;
const GITHUB_UA = "voice-agent-prompts-worker";
const submitBuckets = new Map<string, { count: number; resetAt: number }>();

const SUBMIT_LIMITS: Record<string, number> = {
  name: 120,
  contact: 120,
  title: 100,
  opening: 400,
  prompt: 30000,
  notes: 2000,
  languages: 200,
};
const DOGRAH_KIND = "Dograh Workflow JSON";
// GitHub issue bodies max out at 65,536 chars; leave room for the other fields.
const DOGRAH_MAX_CHARS = 60000;
const LIVEKIT_KIND = "LiveKit Agent Code (agent.py)";
const CODE_KINDS: Record<string, { fence: string; max: number }> = {
  [DOGRAH_KIND]: { fence: "json", max: DOGRAH_MAX_CHARS },
  [LIVEKIT_KIND]: { fence: "python", max: DOGRAH_MAX_CHARS },
};
const SUBMIT_KINDS = new Set(["Full Agent Blueprint", "Reusable Building Block", DOGRAH_KIND, LIVEKIT_KIND]);
const SUBMIT_CATEGORIES = new Set([
  "healthcare",
  "sales",
  "support",
  "finance",
  "hospitality",
  "recruiting",
  "real-estate",
  "education",
  "multilingual",
  "other",
]);
const SUBMIT_DIRECTIONS = new Set(["inbound", "outbound", "both"]);
const LICENSE_LABEL =
  "I confirm this prompt contains no secrets/PII and may be published under CC-BY-4.0.";

function b64url(bytes: Uint8Array): string {
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function b64urlDecode(text: string): string {
  const pad = text.replace(/-/g, "+").replace(/_/g, "/");
  return atob(pad + "=".repeat((4 - (pad.length % 4)) % 4));
}

async function hmac(secret: string, data: string): Promise<string> {
  const key = await crypto.subtle.importKey(
    "raw",
    new TextEncoder().encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"]
  );
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(data));
  return b64url(new Uint8Array(sig));
}

function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

/** State carries the opener's origin, signed so the callback can trust it. */
async function makeOAuthState(env: Env, origin: string): Promise<string> {
  const nonce = b64url(crypto.getRandomValues(new Uint8Array(16)));
  const payload = b64url(
    new TextEncoder().encode(JSON.stringify({ o: origin, n: nonce, e: Date.now() + OAUTH_STATE_TTL_MS }))
  );
  return `${payload}.${await hmac(env.GITHUB_CLIENT_SECRET!, payload)}`;
}

async function readOAuthState(env: Env, state: string): Promise<string | null> {
  const [payload, sig] = state.split(".");
  if (!payload || !sig) return null;
  if (!timingSafeEqual(sig, await hmac(env.GITHUB_CLIENT_SECRET!, payload))) return null;
  try {
    const data = JSON.parse(b64urlDecode(payload)) as { o?: string; e?: number };
    if (!data.o || !data.e || data.e < Date.now()) return null;
    return data.o;
  } catch {
    return null;
  }
}

/** Only exact origins from ALLOWED_ORIGIN may receive a token (never "*"). */
function isTrustedOpener(env: Env, origin: string): boolean {
  return getAllowedOrigins(env).filter((o) => o !== "*").includes(origin);
}

/** Popup page that hands the result to the site and closes itself. */
function authResultPage(targetOrigin: string | null, message: Record<string, unknown>): Response {
  const payload = JSON.stringify({ type: "vap-github-auth", ...message }).replace(/</g, "\\u003c");
  const target = JSON.stringify(targetOrigin ?? "").replace(/</g, "\\u003c");
  const html = `<!DOCTYPE html><html><head><meta charset="utf-8"><title>GitHub sign-in</title></head>
<body style="font-family:system-ui;padding:24px">
<p id="m">Finishing sign-in…</p>
<script>
(function () {
  var msg = ${payload};
  var target = ${target};
  if (window.opener && target) {
    window.opener.postMessage(msg, target);
    window.close();
  }
  document.getElementById("m").textContent = msg.installed
    ? "App installed. You can close this window and submit prompts from the site."
    : msg.error
      ? "Sign-in failed: " + msg.error + ". You can close this window."
      : "Signed in. You can close this window.";
})();
</script></body></html>`;
  return new Response(html, {
    status: 200,
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "Referrer-Policy": "no-referrer",
      "X-Content-Type-Options": "nosniff",
      "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'",
    },
  });
}

async function handleAuthLogin(url: URL, env: Env): Promise<Response> {
  const opener = url.searchParams.get("origin") || "";
  if (!env.GITHUB_CLIENT_ID || !env.GITHUB_CLIENT_SECRET) {
    return authResultPage(isTrustedOpener(env, opener) ? opener : null, {
      error: "GitHub sign-in is not configured",
    });
  }
  if (!isTrustedOpener(env, opener)) {
    return new Response("Origin not allowed", { status: 403 });
  }
  const authorize = new URL("https://github.com/login/oauth/authorize");
  authorize.searchParams.set("client_id", env.GITHUB_CLIENT_ID);
  authorize.searchParams.set("redirect_uri", `${url.origin}/auth/callback`);
  authorize.searchParams.set("scope", OAUTH_SCOPE);
  authorize.searchParams.set("state", await makeOAuthState(env, opener));
  authorize.searchParams.set("allow_signup", "true");
  return Response.redirect(authorize.toString(), 302);
}

async function handleAuthCallback(url: URL, env: Env): Promise<Response> {
  // GitHub also lands here right after someone installs the App.
  if (url.searchParams.get("setup_action") && !url.searchParams.get("state")) {
    return authResultPage(null, { installed: true });
  }
  const opener = await readOAuthState(env, url.searchParams.get("state") || "");
  if (!opener || !isTrustedOpener(env, opener)) {
    return authResultPage(null, { error: "Sign-in link expired. Please try again" });
  }
  const code = url.searchParams.get("code");
  if (!code) {
    return authResultPage(opener, { error: url.searchParams.get("error") || "Sign-in was cancelled" });
  }

  const tokenRes = await fetch("https://github.com/login/oauth/access_token", {
    method: "POST",
    headers: { Accept: "application/json", "Content-Type": "application/json", "User-Agent": GITHUB_UA },
    body: JSON.stringify({
      client_id: env.GITHUB_CLIENT_ID,
      client_secret: env.GITHUB_CLIENT_SECRET,
      code,
      redirect_uri: `${url.origin}/auth/callback`,
    }),
  });
  const tokenData = (await tokenRes.json().catch(() => ({}))) as { access_token?: string; error?: string };
  if (!tokenData.access_token) {
    return authResultPage(opener, { error: tokenData.error || "Could not complete sign-in" });
  }

  const userRes = await fetch("https://api.github.com/user", {
    headers: {
      Authorization: `Bearer ${tokenData.access_token}`,
      Accept: "application/vnd.github+json",
      "User-Agent": GITHUB_UA,
    },
  });
  const user = (await userRes.json().catch(() => ({}))) as { login?: string; name?: string | null };
  if (!user.login) {
    return authResultPage(opener, { error: "Could not read your GitHub profile" });
  }
  logEvent({ event: "github_sign_in" });
  return authResultPage(opener, {
    token: tokenData.access_token,
    login: user.login,
    name: (user.name || "").slice(0, 120),
  });
}

async function isSubmitRateLimited(request: Request): Promise<boolean> {
  const ip = request.headers.get("CF-Connecting-IP") || "unknown";
  const now = Date.now();
  const existing = submitBuckets.get(ip);
  if (!existing || existing.resetAt <= now) {
    if (submitBuckets.size >= MAX_RATE_KEYS) {
      const oldest = submitBuckets.keys().next().value;
      if (oldest) submitBuckets.delete(oldest);
    }
    submitBuckets.set(ip, { count: 1, resetAt: now + SUBMIT_WINDOW_MS });
    return false;
  }
  existing.count += 1;
  return existing.count > SUBMIT_MAX_PER_WINDOW;
}

function str(value: unknown): string {
  return typeof value === "string" ? value.trim() : "";
}

/** Same layout GitHub uses when rendering the submit-prompt.yml issue form. */
function formatIssueBody(f: Record<string, string>): string {
  const section = (label: string, value: string) => `### ${label}\n\n${value || "_No response_"}`;
  return [
    section("Your Name", f.name),
    section("Contact (GitHub handle or email)", f.contact),
    section("Prompt / Agent Title", f.title),
    section("Type", f.kind),
    section("Category", f.category),
    section("Call Direction", f.direction),
    section("Languages", f.languages),
    section("Opening Line", f.opening),
    section(
      "Prompt Content",
      CODE_KINDS[f.kind] ? "```" + CODE_KINDS[f.kind].fence + "\n" + f.prompt + "\n```" : f.prompt
    ),
    section("Tools, Variables, or Test Scenarios (optional)", f.notes),
    section("License Confirmation", `- [X] ${LICENSE_LABEL}`),
  ].join("\n\n");
}

async function handleSubmit(request: Request, env: Env, origin: string | null): Promise<Response> {
  const auth = request.headers.get("Authorization") || "";
  const token = auth.startsWith("Bearer ") ? auth.slice(7).trim() : "";
  if (!token || token.length > 255) {
    return json({ error: "Sign in with GitHub first" }, env, origin, 401);
  }
  if (await isSubmitRateLimited(request)) {
    return json({ error: "Too many submissions. Please wait a few minutes" }, env, origin, 429);
  }
  const parsed = await readJsonLimited(request, MAX_SUBMIT_BYTES);
  if (!parsed.ok) return json({ error: parsed.error }, env, origin, parsed.status);
  const d = parsed.data;

  const f: Record<string, string> = {
    name: str(d.name),
    contact: str(d.contact),
    title: str(d.title),
    kind: str(d.kind),
    category: str(d.category),
    direction: str(d.direction),
    languages: str(d.languages) || "en",
    opening: str(d.opening),
    prompt: str(d.prompt),
    notes: str(d.notes),
  };
  const errors: string[] = [];
  for (const key of ["name", "contact", "title", "prompt"]) {
    if (!f[key]) errors.push(`${key} is required`);
  }
  const limits = { ...SUBMIT_LIMITS, ...(CODE_KINDS[f.kind] ? { prompt: CODE_KINDS[f.kind].max } : {}) };
  for (const [key, max] of Object.entries(limits)) {
    if (f[key].length > max) errors.push(`${key} exceeds ${max} characters`);
  }
  if (CODE_KINDS[f.kind] && f.prompt.includes("```")) {
    errors.push("code must not contain ``` (triple backticks)");
  }
  if (f.kind === LIVEKIT_KIND && !/\blivekit\b/.test(f.prompt)) {
    errors.push("this doesn't look like a LiveKit agent.py");
  }
  if (f.kind === DOGRAH_KIND && f.prompt) {
    try {
      const wf = (JSON.parse(f.prompt) as { workflow_definition?: { nodes?: unknown; edges?: unknown } })
        .workflow_definition;
      if (!wf || !Array.isArray(wf.nodes) || !Array.isArray(wf.edges)) {
        errors.push("Dograh JSON needs workflow_definition with nodes and edges");
      }
    } catch {
      errors.push("Dograh JSON is not valid JSON");
    }
  }
  if (!SUBMIT_KINDS.has(f.kind)) errors.push("invalid type");
  if (!SUBMIT_CATEGORIES.has(f.category)) errors.push("invalid category");
  if (!SUBMIT_DIRECTIONS.has(f.direction)) errors.push("invalid direction");
  if (d.license !== true) errors.push("license confirmation is required");
  if (errors.length) return json({ error: errors.join("; ") }, env, origin, 400);

  const ghRes = await fetch(`https://api.github.com/repos/${REPO_OWNER}/${REPO_NAME}/issues`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
      "User-Agent": GITHUB_UA,
      "X-GitHub-Api-Version": "2022-11-28",
    },
    body: JSON.stringify({
      title: `[Prompt Submission]: ${f.title}`,
      body: formatIssueBody(f),
      // Only applied when the submitter has push access; the submissions
      // workflow adds it for everyone else.
      labels: ["prompt-submission"],
    }),
  });
  if (ghRes.status === 401) {
    return json({ error: "Your GitHub sign-in expired. Please sign in again" }, env, origin, 401);
  }
  if (!ghRes.ok) {
    const detail = (await ghRes.json().catch(() => ({}))) as { message?: string };
    logEvent({ event: "submit_failed", status: ghRes.status, message: detail.message });
    return json({ error: detail.message || `GitHub error ${ghRes.status}` }, env, origin, 502);
  }
  const issue = (await ghRes.json()) as { html_url: string; number: number };
  logEvent({ event: "submit_created", issue: issue.number });
  return json({ ok: true, url: issue.html_url, number: issue.number }, env, origin);
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin");
    const country = (request as Request & { cf?: { country?: string } }).cf?.country ?? null;

    if (request.method === "OPTIONS") {
      if (!isOriginAllowed(env, origin)) {
        return new Response(null, { status: 403 });
      }
      return new Response(null, { status: 204, headers: corsHeaders(env, origin) });
    }

    if (request.method === "POST") {
      if (!isOriginAllowed(env, origin)) {
        return json({ error: "Origin not allowed" }, env, origin, 403);
      }
      if (await isRateLimited(request)) {
        return json({ error: "Too many requests" }, env, origin, 429);
      }
    }

    try {
      if (request.method === "GET" && url.pathname === "/health") {
        return json({ ok: true }, env, origin);
      }

      if (request.method === "GET" && url.pathname === "/auth/login") {
        return await handleAuthLogin(url, env);
      }

      if (request.method === "GET" && url.pathname === "/auth/callback") {
        return await handleAuthCallback(url, env);
      }

      if (request.method === "POST" && url.pathname === "/submit") {
        return await handleSubmit(request, env, origin);
      }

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
        return json({ stats }, env, origin, 200, "no-store");
      }

      if (request.method === "POST" && url.pathname === "/event") {
        const parsed = await readJsonLimited(request);
        if (!parsed.ok) return json({ error: parsed.error }, env, origin, parsed.status);
        const payload = parsed.data;
        const eventType = String(payload.event_type ?? "");
        if (!ALLOWED_EVENTS.has(eventType)) {
          return json({ error: "Invalid event_type" }, env, origin, 400);
        }
        const rawAgentId = typeof payload.agent_id === "string" ? payload.agent_id : null;
        const agentId = rawAgentId && (await isKnownAgentId(rawAgentId)) ? rawAgentId : null;
        const rawPlatform = typeof payload.platform === "string" ? payload.platform : null;
        const platform = rawPlatform && ALLOWED_PLATFORMS.has(rawPlatform) ? rawPlatform : null;
        const searchQuery =
          typeof payload.search_query === "string"
            ? payload.search_query.trim().slice(0, 80)
            : null;
        const rawClientId = typeof payload.client_id === "string" ? payload.client_id : null;
        const clientId = rawClientId && VOTER_ID_RE.test(rawClientId) ? rawClientId : null;
        const metaJson =
          payload.meta && typeof payload.meta === "object" && !Array.isArray(payload.meta)
            ? JSON.stringify(payload.meta).slice(0, 256)
            : null;

        await env.DB.prepare(
          `INSERT INTO telemetry_events
             (event_type, agent_id, platform, search_query, country, client_id, meta_json)
           VALUES (?, ?, ?, ?, ?, ?, ?)`
        )
          .bind(eventType, agentId, platform, searchQuery, country, clientId, metaJson)
          .run();

        logEvent({ event: "telemetry", event_type: eventType, agent_id: agentId, platform, country });
        return json({ ok: true }, env, origin);
      }

      if (request.method === "GET" && url.pathname === "/traffic/today") {
        // Unique visitors since midnight UTC, and the top 3 countries by visitors.
        const [visitors, countries] = await env.DB.batch([
          env.DB.prepare(
            `SELECT COUNT(DISTINCT client_id) AS n FROM telemetry_events
             WHERE event_type = 'page_view' AND created_at >= date('now')`
          ),
          env.DB.prepare(
            `SELECT country, COUNT(DISTINCT client_id) AS visitors FROM telemetry_events
             WHERE event_type = 'page_view' AND created_at >= date('now')
               AND country IS NOT NULL AND country != 'XX'
             GROUP BY country ORDER BY visitors DESC, country LIMIT 3`
          ),
        ]);
        return json(
          {
            visitors: (visitors.results[0] as { n?: number } | undefined)?.n ?? 0,
            top_countries: countries.results,
          },
          env,
          origin,
          200,
          "public, max-age=60"
        );
      }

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
               ORDER BY s.unique_copies DESC, s.upvotes DESC`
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
          origin,
          200,
          "public, max-age=30, stale-while-revalidate=60"
        );
      }

      const downloadMatch = url.pathname.match(/^\/stats\/([^/]+)\/download$/);
      if (request.method === "POST" && downloadMatch) {
        const agentId = decodeURIComponent(downloadMatch[1]);
        if (!(await isKnownAgentId(agentId))) {
          return json({ error: "Unknown agent_id" }, env, origin, 404);
        }
        const parsed = await readJsonLimited(request);
        if (!parsed.ok) return json({ error: parsed.error }, env, origin, parsed.status);
        const body = parsed.data;
        const clientId = typeof body.client_id === "string" ? body.client_id : "";
        const action = body.action === "copy" ? "copy" : "download";
        const platform =
          typeof body.platform === "string" && ALLOWED_PLATFORMS.has(body.platform)
            ? body.platform
            : null;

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

      const voteMatch = url.pathname.match(/^\/stats\/([^/]+)\/vote$/);
      if (request.method === "POST" && voteMatch) {
        const agentId = decodeURIComponent(voteMatch[1]);
        if (!(await isKnownAgentId(agentId))) {
          return json({ error: "Unknown agent_id" }, env, origin, 404);
        }
        const parsed = await readJsonLimited(request);
        if (!parsed.ok) return json({ error: parsed.error }, env, origin, parsed.status);
        const payload = parsed.data;
        const voterId = typeof payload.voter_id === "string" ? payload.voter_id : "";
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
