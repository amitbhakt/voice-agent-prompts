# Contributing to `voice-agent-prompts`

Thanks for helping build the open, cross-platform Voice AI prompt library!

## Add a New Agent Blueprint (5 Minutes)

1. Pick a category folder under `agents/` (e.g. `healthcare`, `sales`, `support`, `finance`, `hospitality`, `recruiting`, `real-estate`, `education`, `insurance`, `automotive`, `logistics`, `research`, `telecom`, `utilities`, `home-services`, `training`, `legal`, `government`, `multilingual`).
2. Create `agents/<category>/<your-agent-id>/` with:
   - `agent.yaml` (matches `schema/agent.schema.json`)
   - `prompts/*.md` (clean, voice-friendly instructions)
3. Include **at least 2 `evals`**: 1 happy path + 1 edge case or safety scenario.
4. Keep prompts **voice-first & cache-friendly**:
   - Use `{{placeholders}}` instead of real company names, emails, or phone numbers.
   - No markdown bullets, emojis, or URLs in `opening_line` or `end` prompts.
   - 1–2 short sentences per spoken turn.
   - Never commit API keys, secrets, or real caller PII.
5. Run checks and rebuild exports:
   ```bash
   uv run vap validate
   uv run pytest
   uv run vap build
   ```
6. Open a PR!

## Add a Building Block

Drop a single reusable Markdown snippet in `building-blocks/<name>.md` explaining when to use it and giving a clean copy-paste `text` block.

## License

- Code, schemas, exporters, and CLI: **MIT**
- Prompts under `agents/` and `building-blocks/`: **CC-BY-4.0**
