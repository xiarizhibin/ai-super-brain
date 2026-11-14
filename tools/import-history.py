"""Import local agent histories into 00_INBOX with redaction and source manifests."""
from __future__ import annotations
import json
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path

HOME = Path(os.environ.get("AI_BRAIN_HOME", r"C:\Users\Administrator\ai-super-brain"))
USER = Path(r"C:\Users\Administrator")
OUT = HOME / "00_INBOX" / "imported"
MAX_BYTES = 12 * 1024 * 1024

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN [^-]+ PRIVATE KEY-----.*?-----END [^-]+ PRIVATE KEY-----", re.S | re.I), "[REDACTED_PRIVATE_KEY]"),
    (re.compile(r"(?i)(authorization\s*:\s*bearer\s+)[^\s\"']+"), r"\1[REDACTED_TOKEN]"),
    (re.compile(r"(?i)(\b(?:ghp|github_pat|xoxb|xoxp|sk-[A-Za-z0-9_-]{10,})[A-Za-z0-9_-]+)"), "[REDACTED_TOKEN]"),
    (re.compile(r"(?i)(\b(?:password|passwd|secret|api[_-]?key|access[_-]?token)\s*[=:]\s*)[^\s,;\"']+"), r"\1[REDACTED]"),
    (re.compile(r"(?i)(\b(?:cookie|set-cookie)\s*:\s*)[^\r\n]+"), r"\1[REDACTED_COOKIE]"),
    # Redact standalone long token-like strings, including legacy bare hex API keys.
    (re.compile(r"(?<![A-Za-z0-9])(?=[A-Za-z0-9_-]{32,}(?![A-Za-z0-9]))[A-Za-z0-9_-]{32,}(?![A-Za-z0-9])"), "[REDACTED_LONG_TOKEN]"),
]

def redact(value: str) -> str:
    for pattern, replacement in SECRET_PATTERNS:
        value = pattern.sub(replacement, value)
    return value

def safe_name(name: str) -> str:
    return re.sub(r"-+", "-", re.sub(r"[^A-Za-z0-9_.-]", "-", name))[:180]

def write_text(dest: Path, text: str) -> int:
    text = redact(text)
    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) > MAX_BYTES:
        encoded = encoded[:MAX_BYTES] + b"\n\n[TRUNCATED_AT_12MB]\n"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(encoded)
    return len(encoded)

def copy_text_file(src: Path, dest: Path) -> int:
    try:
        return write_text(dest, src.read_text(encoding="utf-8", errors="replace"))
    except OSError as exc:
        return write_text(dest.with_suffix(dest.suffix + ".error.txt"), f"Read error for {src}: {exc}")

def import_claude(manifest):
    src = USER / ".claude" / "history.jsonl"
    if src.exists():
        n = copy_text_file(src, OUT / "claude" / "history.jsonl")
        manifest.append({"source": "claude", "path": str(src), "bytes": n})
    sessions = USER / "AppData" / "Local" / "Claude-3p" / "claude-code-sessions"
    count = 0; total = 0
    if sessions.exists():
        for item in sessions.rglob("*.json"):
            rel = item.relative_to(sessions)
            dest = OUT / "claude-code" / "sessions" / safe_name(str(rel).replace("\\\\", "__"))
            total += copy_text_file(item, dest); count += 1
    manifest.append({"source": "claude-code", "path": str(sessions), "files": count, "bytes": total})

def import_dsh(manifest):
    root = USER / ".dsh" / "storages" / "session_projcache" / "sessions"
    count = 0; total = 0
    if root.exists():
        for src in root.glob("*.json"):
            dest = OUT / "deepseek-harness" / "sessions" / safe_name(src.name)
            total += copy_text_file(src, dest); count += 1
    manifest.append({"source": "deepseek-harness", "path": str(root), "files": count, "bytes": total})

def import_jsonl_tree(source_name: str, root: Path, include_names: tuple[str, ...], exclude_parts: tuple[str, ...], manifest):
    count = 0; total = 0
    if root.exists():
        for src in root.rglob("*.jsonl"):
            if any(part.lower() in exclude_parts for part in src.parts):
                continue
            if include_names and not any(token in src.name.lower() for token in include_names):
                continue
            rel = src.relative_to(root)
            dest = OUT / source_name / safe_name(str(rel).replace("\\", "__"))
            total += copy_text_file(src, dest); count += 1
    manifest.append({"source": source_name, "path": str(root), "files": count, "bytes": total})

def query_rows(db: Path, sql: str):
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()

def import_openmausbot(manifest):
    db = USER / ".openmausbot" / "messages.db"
    dest = OUT / "openmausbot" / "messages.jsonl"
    rows = []
    if db.exists():
        try:
            rows = query_rows(db, "SELECT thread_id,id,at,role,kind,text FROM messages ORDER BY at,id")
        except Exception as exc:
            write_text(dest.with_suffix(".error.txt"), str(exc))
    text = "\n".join(json.dumps({"thread_id":r[0],"id":r[1],"at":r[2],"role":r[3],"kind":r[4],"text":r[5]}, ensure_ascii=False) for r in rows)
    n = write_text(dest, text)
    manifest.append({"source": "openmausbot", "path": str(db), "rows": len(rows), "bytes": n})

def import_openclaw(manifest):
    db = USER / ".openclaw" / "agents" / "main" / "agent" / "openclaw-agent.sqlite"
    dest = OUT / "openclaw" / "transcript-events.jsonl"
    rows = []
    if db.exists():
        try:
            rows = query_rows(db, "SELECT session_id,seq,event_json,created_at FROM transcript_events ORDER BY session_id,seq")
        except Exception as exc:
            write_text(dest.with_suffix(".error.txt"), str(exc))
    text = "\n".join(json.dumps({"session_id":r[0],"seq":r[1],"event":r[2],"created_at":r[3]}, ensure_ascii=False) for r in rows)
    n = write_text(dest, text)
    manifest.append({"source": "openclaw", "path": str(db), "rows": len(rows), "bytes": n})

def import_workbuddy(manifest):
    root = USER / ".workbuddy"
    count = 0; total = 0
    for folder in (root / "memory", root / "sessions", root / "plans"):
        if not folder.exists():
            continue
        for src in folder.rglob("*"):
            if not src.is_file() or src.suffix.lower() not in {".json", ".jsonl", ".md", ".txt"}:
                continue
            rel = src.relative_to(root)
            dest = OUT / "workbuddy" / safe_name(str(rel).replace("\\", "__"))
            total += copy_text_file(src, dest); count += 1
    manifest.append({"source": "workbuddy", "path": str(root), "files": count, "bytes": total})

def import_codex(manifest):
    root = USER / ".codex"
    count = 0; total = 0
    sessions = root / "sessions"
    if sessions.exists():
        for src in sessions.rglob("*.jsonl"):
            rel = src.relative_to(root)
            dest = OUT / "codex" / safe_name(str(rel).replace("\\", "__"))
            total += copy_text_file(src, dest); count += 1
    for src in (root / "history.jsonl", root / "session_index.jsonl", root / "transcription-history.jsonl"):
        if src.exists():
            dest = OUT / "codex" / safe_name(src.name)
            total += copy_text_file(src, dest); count += 1
    manifest.append({"source": "codex", "path": str(root), "files": count, "bytes": total})

def import_chatgpt_artifacts(manifest):
    # E:\\codex is a dated project-artifact archive, not a standard conversations.json export.
    root = Path(r"E:\\codex")
    allowed = {".md", ".mdx", ".txt", ".json", ".jsonl", ".yaml", ".yml"}
    excluded_parts = {"node_modules", "dist", "build", "vendor", "gopath", "site-packages", "__pycache__"}
    excluded_names = {"key.txt", "package-lock.json", "sha256sums.txt"}
    count = 0; total = 0
    if root.exists():
        for src in root.rglob("*"):
            if not src.is_file() or src.suffix.lower() not in allowed:
                continue
            if any(part.lower() in excluded_parts for part in src.parts):
                continue
            if src.name.lower() in excluded_names or "bookmark" in src.name.lower() or src.name.lower() == "history.json":
                continue
            if "\\outputs\\" not in str(src).lower():
                continue
            rel = src.relative_to(root)
            dest = OUT / "chatgpt-project-artifacts" / safe_name(str(rel).replace("\\", "__"))
            total += copy_text_file(src, dest); count += 1
    manifest.append({"source": "chatgpt-project-artifacts", "path": str(root), "files": count, "bytes": total})

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = [{"imported_at": datetime.now().isoformat(timespec="seconds"), "policy": "text-only, redacted, inbox-only"}]
    import_claude(manifest)
    import_dsh(manifest)
    import_jsonl_tree("kun", USER / ".kun" / "data" / "threads", ("messages", "events", "metadata"), ("cache",), manifest)
    import_openmausbot(manifest)
    import_openclaw(manifest)
    import_workbuddy(manifest)
    import_codex(manifest)
    import_chatgpt_artifacts(manifest)
    write_text(OUT / "IMPORT_MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2))
    print(json.dumps(manifest, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
