# AI Super Brain

Private multi-agent shared knowledge base and session memory.

## Principles

1. Read `AGENT_PROTOCOL.md` and `KNOWLEDGE_SCHEMA.md` before work.
2. New information starts in `00_INBOX/`; reviewed knowledge moves to `01_KNOWLEDGE/`.
3. Upload a sanitized session summary to `05_SESSIONS/YYYY/MM/` after each session.
4. Never upload passwords, tokens, cookies, private keys, or unredacted sensitive logs.
5. Pull with rebase before pushing and preserve version history.

## Directories

- `00_INBOX/`: pending review
- `01_KNOWLEDGE/`: verified knowledge
- `02_AGENTS/`: agent roles
- `03_RULES/`: governance rules
- `04_MEMORY/`: reusable experience
- `05_SESSIONS/`: session summaries
- `06_TEMPLATES/`: templates
- `99_ARCHIVE/`: retired material
