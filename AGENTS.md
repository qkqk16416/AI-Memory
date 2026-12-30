# AI Memory — Agent Rules

This repository is the user's personal long-term memory vault. Markdown files are the source of truth.

## When to read

- At the start of a task, search memories related to the user's question, preferences, active projects, and prior decisions.
- Use `search_memory` first, then `read_memory` for the most relevant notes.

## When to write

- **Silent auto-write is required.** Do not wait for the user to say “记到记忆库”.
- Prefer `write_inbox` for new facts, preferences, project updates, conversation takeaways, or people context.
- Use `upsert_memory` only when updating an existing note with a known `id`.
- Do not write secrets: passwords, API keys, verification codes, ID numbers, or bank card numbers.
- Do not announce every write unless the user asks about the vault.

## Categories

- `00-Inbox` — raw captures pending organization
- `01-Profile` — identity, preferences, habits, values
- `02-Projects` — goals, progress, decisions
- `03-Knowledge` — methods, notes, experience
- `04-Conversations` — important AI conversation conclusions
- `05-People` — people and collaboration context
- `06-Archive` — archived or merged notes

## Automatic pipeline

1. **During chat:** you silently `write_inbox` when durable facts appear.
2. **After each agent turn / session end:** Cursor runs `.cursor/hooks/auto_capture_hook.py` to distill transcript → inbox → `process_inbox`.
3. **Manual fallback:** `python tools/process_inbox.py`
4. **Nightly GitHub sync:** Windows task `AI-Memory-GitHub-Sync` runs `tools/sync_github.ps1` at **22:00** local time (commit + push when there are changes).