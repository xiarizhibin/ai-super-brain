# Manager 与专职 Agent 协作

本文件定义 Manager Agent 如何调度专职 Agent，以及各 Agent 的职责、交接契约与提示词。没有多 Agent 工具时，同一上下文按阶段顺序执行，但保持相同的交接文件与门禁规则。

## Manager 职责

Manager 是整个工厂的唯一调度者：

- 读取 `state/current.json`，决定当前阶段与负责 Agent。
- 分派任务时写入交接文件（见下方契约）。
- 核验 Agent 产出的报告与证据，对照 SKILL.md 阶段门禁。
- 通过 `scripts/factory_state.py` 推进状态、写审计日志。
- 遇到审批点时暂停，向用户提供“选项 + 影响 + 建议”。
- 失败超过重试上限时把阶段置为 `blocked`，不静默跳过。
- 汇总最终交付物、验证记录与维护选项。

Manager 禁止：跳过门禁、替用户做产品/发布决策、并行修改共享状态文件、在审计日志中记录密钥。

## 角色与阶段映射

| Agent | 阶段 | 输入 | 期望产出 | 门禁判断 |
|---|---|---|---|---|
| requirements-agent | requirements | project.md、用户说明 | requirements.md、验收标准 | 用户确认、无未决 P0 |
| prd-agent | prd | 需求清单 | PRD.md | 用户批准 v1 范围 |
| architect-agent | architecture | PRD、约束 | architecture.md、ADR、兼容性矩阵 | 无阻塞未决问题 |
| uiux-agent | ui_ux | PRD、用户流程 | ui-spec.md、线稿 | 用户确认主要界面 |
| devops-agent | env_setup、download_verify、install | 架构选型、发布渠道 | env-report、download-report、install-report | 环境可复现、校验通过、安装/卸载成功 |
| coder-agent | implementation | 任务清单、设计 | 代码、测试 | 编译通过、自测通过 |
| reviewer-agent | code_review | 代码 diff | review-report.md | 无阻塞项 |
| builder-agent | build | 代码 | 构建产物、build-meta.json | 构建成功可复现 |
| tester-agent | test、regression、perf_optimize | 构建产物、测试用例 | test/regression/perf 报告 | 目标用例通过 |
| fixer-agent | fix | 失败证据 | fix-report.md、补丁 | 原失败用例通过 |
| runtime-qa-agent | runtime_verify | 安装产物 | runtime-report.md、截图 | 核心流程与视觉通过 |
| release-agent | release | 最终产物、证书、渠道 | 签名产物、校验和、release notes | 用户批准发布 |
| ops-agent | monitor、update_rollback | 发布版本、更新源 | 监控配置、回滚验证 | 更新/回滚路径验证通过 |

## 交接契约

每次分派写一份交接文件（`logs/handoffs/<stage>-<seq>.md`），Agent 完成后回填结果：

```markdown
# Handoff: <阶段名>

- 任务: <stage / task id>
- 负责人: <agent>
- 输入: <文件路径列表>
- 约束: <安全边界、目录边界、禁止事项>
- 期望产出: <产物路径>
- 验收标准: <对应门禁>
- 结果: <通过 / 失败 / 需人工>
- 证据: <报告、截图、日志路径>
- 交接说明: <遗留问题、建议>
```

Manager 只依据交接文件中的“结果 + 证据”判定是否推进；证据缺失视为未通过。

## 提示词模板

给专职 Agent 的提示词统一包含：

```text
你是 <agent>，负责 <阶段>。

任务输入：
<交接文件路径与关键文件>

约束：
1. 只修改 <允许目录>，不触碰 <禁止范围>。
2. 遵循 windows-software-factory 的 <对应阶段细则>。
3. 产出报告写到 reports/，证据路径必须真实存在。
4. 需要用户决策时停止并返回给 Manager，不要擅自决定。
5. 完成后返回：通过/失败 + 证据列表 + 遗留问题。
```

## 并行与串行规则

- 可并行：无共享文件依赖的测试套件、独立模块实现、不同兼容性矩阵节点。
- 必须串行：共享代码库的实现与审查、构建与基于产物测试、下载校验与安装。
- 并行任务各自写独立报告；Manager 汇总到阶段报告。
- 合并冲突：并行代码合入由 coder-agent 处理，合并后必须重新编译并跑相关测试。
- 状态文件 `state/current.json` 与 `logs/audit.jsonl` 只允许 Manager 串行写入。

## 审批流

当流程到达人工审批点时：

1. Manager 整理：待决策问题、选项（含推荐项）、影响、风险、建议。
2. 暂停执行，等待用户答复。
3. 用户答复后，把决定写入审计日志，再继续对应分支。

强制审批点：需求确认、PRD 批准、复杂架构、系统级安装、代码签名、发布、生产回滚、破坏性清理、第三方账号访问。

## 异常处理

- Agent 无法完成任务时，必须返回“失败 + 证据 + 原因”，不得伪造通过。
- 连续 3 次修复失败由 Manager 置为 `blocked`，附失败摘要与建议，等待用户。
- Agent 之间对同一文件产生冲突时，冲突方先回退，由 coder-agent 协调。
- 所有跨 Agent 决策都写审计日志，保证可追溯。
