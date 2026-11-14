# 知识条目格式

每条知识使用 Markdown，并包含以下元数据：

```yaml
id: KB-YYYYMMDD-topic
status: draft | reviewed | verified | archived
confidence: low | medium | high
source: 来源或会话路径
created_by: agent-name
created_at: YYYY-MM-DD
reviewed_at: YYYY-MM-DD
```

正文建议包含：结论、适用条件、证据、示例、限制、关联条目。

## 写入规则

- 事实与推测分开写。
- 外部信息保留来源链接和访问日期。
- 结论发生变化时新增版本记录，不删除历史证据。
- 含秘密、凭据或个人隐私的内容必须脱敏后再写入。
