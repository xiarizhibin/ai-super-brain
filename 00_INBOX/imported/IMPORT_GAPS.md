# 历史会话导入缺口

扫描范围：`C:\Users\Administrator`、`%APPDATA%`、`%LOCALAPPDATA%`、`E:\codex`。

## 已找到并导入

- Claude CLI：`C:\Users\Administrator\.claude\history.jsonl`
- Claude Code：`%LOCALAPPDATA%\Claude-3p\claude-code-sessions\`
- DeepSeek Harness：`C:\Users\Administrator\.dsh\storages\session_projcache\sessions\`
- Kun：`C:\Users\Administrator\.kun\data\threads\`
- OpenMausBot：`C:\Users\Administrator\.openmausbot\messages.db` 的 messages 表
- OpenClaw：`C:\Users\Administrator\.openclaw\agents\main\agent\openclaw-agent.sqlite` 的 transcript_events 表
- Workbuddy：`C:\Users\Administrator\.workbuddy\memory`、`sessions`、`plans` 中的文本文件
- ChatGPT 项目成果：`E:\codex` 下 `outputs` 目录中的 33 个文档、报告和配置说明
- Codex：`C:\Users\Administrator\.codex\sessions` 下 24 个 rollout JSONL 会话，另含历史索引文件

## 未发现可导入的本地会话正文

- ChatGPT：`E:\codex` 不是标准 `conversations.json` 导出包，未发现完整 Web 对话正文；目前已导入其中的项目成果文档。若要完整对话，需要 ChatGPT 数据导出包。
- OpenCode：只发现应用壳和缓存目录，未发现会话正文；需要在 OpenCode 中导出会话，或提供其实际数据目录。
- Muse：只发现 `muse-web\engine.log`，没有会话正文；需要从 Muse 导出会话。

所有已导入内容均位于 `00_INBOX/imported/`，经过文本化和敏感信息脱敏，尚未自动提升为正式知识或规则。