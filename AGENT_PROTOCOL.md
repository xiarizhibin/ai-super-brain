# Agent 协作协议

## 每次任务开始

1. 拉取最新仓库：`git pull --rebase`。
2. 阅读与当前任务相关的知识条目和规则。
3. 记录任务目标、输入、假设和输出位置。

## 会话结束上传

1. 复制 `06_TEMPLATES/session-summary.md` 到 `05_SESSIONS/YYYY/MM/YYYY-MM-DD-<topic>.md`。
2. 删除敏感信息并填写结论、证据、未解决问题和下一步。
3. 将可复用经验单独提炼到 `04_MEMORY/` 或 `01_KNOWLEDGE/`。
4. `git pull --rebase` 后提交并推送。

## 冲突处理

- 不直接覆盖他人提交。
- 冲突先保留双方内容，人工合并后再提交。
- 低置信度内容进入 `00_INBOX/`，不得直接当作事实使用。
