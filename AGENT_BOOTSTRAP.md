# 本机 Agent 接入说明

共享知识库路径：`C:\Users\Administrator\ai-super-brain`

启动任务前执行：

```powershell
& "$env:AI_BRAIN_HOME\tools\brain-sync.ps1"
```

读取：`README.md`、`AGENT_PROTOCOL.md`、`KNOWLEDGE_SCHEMA.md`，再按任务读取 `01_KNOWLEDGE/`、`03_RULES/`、`04_MEMORY/`、`05_SESSIONS/`；需要追溯历史项目时搜索 `00_INBOX/imported/`，其中内容必须先核验，不得直接当作事实或规则。

会话结束时，Agent 先把结构化总结保存为临时 Markdown 文件，然后执行：

```powershell
& "$env:AI_BRAIN_HOME\tools\brain-upload.ps1" `
  -SummaryFile 'C:\Temp\current-session.md' `
  -Topic '主题' `
  -AgentName 'agent-name'
```

历史记录先导入收件箱，不直接当作已确认知识：

```powershell
& "$env:AI_BRAIN_HOME\tools\brain-import.ps1" `
  -Source 'C:\path\to\old-records' `
  -Label 'agent-name'
```

禁止上传密码、Token、Cookie、私钥、凭据和未脱敏日志。