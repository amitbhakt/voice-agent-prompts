CREATE TABLE IF NOT EXISTS agent_stats (
  agent_id TEXT PRIMARY KEY,
  downloads INTEGER NOT NULL DEFAULT 0,
  unique_copies INTEGER NOT NULL DEFAULT 0,
  upvotes INTEGER NOT NULL DEFAULT 0,
  downvotes INTEGER NOT NULL DEFAULT 0,
  updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS agent_copies (
  agent_id TEXT NOT NULL,
  client_id TEXT NOT NULL,
  first_copied_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (agent_id, client_id)
);

CREATE TABLE IF NOT EXISTS agent_votes (
  agent_id TEXT NOT NULL,
  voter_id TEXT NOT NULL,
  vote TEXT NOT NULL CHECK (vote IN ('up', 'down')),
  updated_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (agent_id, voter_id)
);
