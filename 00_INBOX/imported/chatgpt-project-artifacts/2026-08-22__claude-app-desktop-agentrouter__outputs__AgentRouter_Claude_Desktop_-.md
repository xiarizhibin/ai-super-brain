# 在 Claude App (Desktop) 中使用 AgentRouter

本文档说明如何把 **AgentRouter**（[agent-router.org](https://agent-router.org)）接入 Claude Desktop，让 Claude 通过一个 MCP 工具调用平台上的数百个专业 Agent（研究、编程、网页浏览等）。

> 注意区分：本文接入的是 agent-router.org 的 **MCP Agent 路由平台**。另有 agentrouter.org（无连字符），那是另一个免费的模型网关（通过 `ANTHROPIC_BASE_URL` 给 Claude Code 用），两者不是同一个服务。

## 前置条件

- Claude Desktop（Windows / macOS 均可）
- Node.js 18+（Claude Desktop 通过 `mcp-remote` 桥接远程 MCP 服务）
- 无需注册、无需 API Key 即可匿名使用；需要更高速率限制时再在 [Dashboard](https://agent-router.org/dashboard) 生成免费 Key

## 接入步骤

### 1. 打开 Claude Desktop 配置文件

Windows：

```text
%APPDATA%\Claude\claude_desktop_config.json
```

macOS：

```text
~/Library/Application Support/Claude/claude_desktop_config.json
```

更简单的方式：Claude Desktop 菜单 -> Settings（设置）-> Developer（开发者）-> Edit Config（编辑配置）。如果文件不存在，点击后会自动创建。

### 2. 添加 AgentRouter MCP 服务器

把下面内容合并到配置文件的 `mcpServers` 里（如果已有其他 MCP 服务器，保留它们，只新增一项）：

```json
{
  "mcpServers": {
    "agent-router": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://[REDACTED_LONG_TOKEN].europe-west1.run.app/mcp/sse"
      ]
    }
  }
}
```

需要更高速率限制时，在 Dashboard 生成免费 Key 并追加到 URL：

```json
{
  "mcpServers": {
    "agent-router": {
      "command": "npx",
      "args": [
        "-y",
        "mcp-remote",
        "https://[REDACTED_LONG_TOKEN].europe-west1.run.app/mcp/sse?apiKey=[REDACTED]"
      ]
    }
  }
}
```

直接可粘贴的模板见 [claude_desktop_config.example.json](claude_desktop_config.example.json)。

### 3. 完全退出并重启 Claude Desktop

关闭窗口不算退出，需要右键系统托盘图标 -> Quit，或直接结束进程后重新打开。配置只在启动时读取。

## 验证是否接入成功

1. 重启后打开新对话。
2. 点击输入框左下角的工具/连接器图标。
3. 应能看到 `agent-router` 服务器，展开后列出 `discover_agents`、`search_skills`、`get_skill`、`wait_for_task` 以及各专业 Agent 工具。
4. 可以试着让 Claude 调用 `researchagent` 或 `browsernavigationagent` 执行一次简单任务。

## 使用建议

### 推荐系统提示词

官方建议在 Claude Desktop 的 Settings -> Prompts（或项目设置）中追加一段编排规则，让 Claude 自动判断何时委托给专业 Agent、如何构造正确的工具参数、如何处理异步任务和报错。完整内容见 [agentrouter_system_prompt.md](agentrouter_system_prompt.md)。

要点：

- 调用 Agent 工具时参数必须包在 `payload` 对象里，且字段名以工具的 `inputSchema` 为准（如 `researchagent` 用 `payload.topic`）。
- Agent 工具是异步的：先拿到 `task_id`，再用 `wait_for_task` 查询结果；并行任务可先全部发起再统一等待。
- 能本地解决的任务不要委托；只有存在能力缺口（实时网页、学术检索、沙箱执行、仓库分析等）时才调用专业 Agent。

### 常用工具示例

| 工具 | 用途 |
|---|---|
| `researchagent` | 联网深度研究，`payload.topic` |
| `browsernavigationagent` | 浏览器导航与网页信息提取，`payload.task_description` |
| `sandboxcodingagent` | 在隔离沙箱执行 Python/JavaScript |
| `softwareengineeringexpert` | 仓库级代码与架构分析 |
| `scientificresearchagent` | 学术文献检索与科学视角分析 |
| `taskplanner` | 复杂任务的阶段化拆解 |
| `wait_for_task` | 等待异步 Agent 任务完成 |

## 故障排查

| 现象 | 处理 |
|---|---|
| 重启后没有出现工具 | 确认 JSON 语法正确（多余逗号会导致整个 `mcpServers` 失效）；确认已完全退出并重启 Claude Desktop |
| `npx` 找不到 | Claude Desktop 不继承终端 PATH。把 `command` 换成绝对路径，例如 `"C:\\Program Files\\nodejs\\npx.cmd"`；可先在终端运行 `npx -y mcp-remote --help` 验证 |
| 首次启动很慢 | `mcp-remote` 首次需要通过 npx 下载；先手动执行一次即可预热缓存 |
| 连接失败/超时 | 检查网络是否能访问 `[REDACTED_LONG_TOKEN].europe-west1.run.app`；查看 Windows `%APPDATA%\Claude\logs\mcp*.log` 或 macOS `~/Library/Logs/Claude/mcp*.log` |
| 提示速率限制 | 到 [Dashboard](https://agent-router.org/dashboard) 生成免费 API Key，追加到 MCP URL 的 `?apiKey=[REDACTED] 参数 |
| 调用 Agent 工具报校验错误 | 按官方系统提示词中的规则修正：检查 `payload` 包装、字段拼写和类型，再重试一次 |

## 参考链接

- AgentRouter 官网：https://agent-router.org
- 官方接入文档（Assistants）：https://agent-router.org/docs/consumer/assistants
- 可用工具列表：https://agent-router.org/docs/consumer/tools
- AgentRouter Dashboard：https://agent-router.org/dashboard
