# 历史会话导入缺口

扫描范围：`C:\Users\Administrator`、`%APPDATA%`、`%LOCALAPPDATA%`。

## 已找到并导入

- Claude CLI：`C:\Users\Administrator\.claude\history.jsonl`
- Claude Code：`%LOCALAPPDATA%\Claude-3p\claude-code-sessions\`
- DeepSeek Harness：`C:\Users\Administrator\.dsh\storages\session_projcache\sessions\`
- Kun：`C:\Users\Administrator\.kun\data\threads\`
- OpenMausBot：`C:\Users\Administrator\.openmausbot\messages.db` 的 messages 表
- OpenClaw：`C:\Users\Administrator\.openclaw\agents\main\agent\openclaw-agent.sqlite` 的 transcript_events 表
- Workbuddy：`C:\Users\Administrator\.workbuddy\memory`、`sessions`、`plans` 中的文本文件

## 未发现可导入的本地会话正文

- ChatGPT：未发现 `ChatGPT` 本地会话目录；Web 会话通常保存在账号云端，需要从 ChatGPT 设置导出数据，或提供导出的压缩包路径。
- OpenCode：只发现应用壳和缓存目录，未发现会话正文；需要在 OpenCode 中导出会话，或提供其实际数据目录。
- Muse：只发现 `muse-web\engine.log`，没有会话正文；需要从 Muse 导出会话。

所有已导入内容均位于 `00_INBOX/imported/`，经过文本化和敏感信息脱敏，尚未自动提升为正式知识或规则。