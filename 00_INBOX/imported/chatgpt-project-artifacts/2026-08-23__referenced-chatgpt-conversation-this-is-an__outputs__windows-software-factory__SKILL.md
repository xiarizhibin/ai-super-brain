---
name: windows-software-factory
description: >-
  把 Windows 软件从项目启动到发布、监控、自动更新的完整生命周期组织成可执行状态机，覆盖需求、PRD、拆解、架构、UI/UX、环境、编码、审查、构建、测试、修复、回归、下载校验、安装、真机验证、性能、发布、监控和回滚，并由 Manager Agent 调度专职 Agent。当用户要求做一个 Windows 软件或要求按完整工程流程从开发推进到发布时使用；不适用于与 Windows 交付无关的普通代码修改。
metadata:
  short-description: Windows 软件从需求到发布的全生命周期自主工厂
---

# Windows Autonomous Software Factory（Windows 自主软件工程工厂）

这是一个面向 AI Agent 的 Windows 软件全生命周期执行框架。它把“项目启动 → 提需求 → 写代码 → UI 设计 → 测试 → 验证 → 修改 → 再测试 → 网页下载 → 解压 → 安装 → 运行 → 发布 → 维护”组织成可检查、可回退、可审计的状态机，而不是一段一次性说明。

## 何时使用

触发条件：

- 用户要求“做一个能在 Windows 上运行/安装/发布的软件”。
- 用户要求按完整软件工程流程推进：需求、开发、测试、发布、验证。
- 用户要求自主软件工厂、Manager 调度多个专职 Agent 完成交付。

不适用于：

- 只修改单个 bug、单个函数或小功能，不要求完整发布流程。
- 纯 Web 前端/后端、移动端、服务器服务等不涉及 Windows 安装交付的任务。
- 用户只讨论概念、明确不要求执行。

## 工作原则

- 状态机驱动：每个阶段必须通过门禁才能推进，Manager 不得跳过门禁。
- 证据优先：任何失败先收集日志、退出码、截图、代码差异，再诊断和修改。
- 小步快跑：每阶段产出可验证的中间产物，状态与审计同步更新。
- 安全默认：破坏性、系统级、发布级操作一律人工审批。
- 自主但有边界：能自动化的全部自动化；需要用户知识或权限时停下来问。

## 输入 / 输出

输入（来自用户对话或 `project.md`）：

- 产品目标、目标用户、核心场景。
- 范围与明确“不做”的事。
- 目标 Windows 版本与架构（如 Windows 10/11、x64/ARM64）。
- 交付形态：便携 zip、EXE/MSI/MSIX、winget、商店。
- 代码仓库位置，或“新建项目”。
- 发布渠道、签名证书位置、更新服务。
- 审批边界：哪些操作必须先问用户。

输出：

- `source/` 可复现代码仓库。
- `build/` 构建产物，`artifacts/` 安装包与校验文件。
- `state/current.json` 当前状态、`state/history.json` 状态历史。
- `logs/audit.jsonl` 审计日志。
- `reports/` 每阶段报告。
- `docs/` 用户文档与发布说明。
- 已验证可下载、可安装、可运行、可卸载的发布物。

## 项目目录结构

```text
<project>/
|-- project.md               # 项目输入、约束、DONE 定义
|-- requirements/            # 需求澄清、PRD、需求拆解
|-- design/                  # 架构、ADR、UI/UX 规范与线稿
|-- source/                  # 源码
|-- tests/                   # 测试代码与测试数据
|-- build/                   # 构建脚本与中间产物
|-- artifacts/               # 安装包、签名、校验和、发布包
|-- state/                   # current.json / history.json
|-- logs/                    # audit.jsonl 与 Agent 日志
|-- reports/                 # 测试、审查、发布等报告
|-- docs/                    # 用户文档、发布说明
|-- tasks/                   # 拆解后的任务文件
`-- .factory/                # 本技能模板与配置（可选）
```

新项目用 `scripts/init_factory.py` 生成；已有仓库则补齐 `state/`、`logs/`、`reports/` 等目录。

## 状态机总览

```text
project_init
  → requirements → prd → breakdown → architecture → ui_ux → env_setup
  → implementation → code_review → build → test
  → regression → download_verify → install → runtime_verify
  → perf_optimize → release → monitor → update_rollback → done

test / code_review / runtime_verify 失败 → fix
fix → 修复后回到 implementation（或相关失败阶段）
fix 超过重试上限 → blocked
任意状态 → blocked（需要人工决策或不可恢复错误）
任意状态 → cancelled（用户取消）
blocked → 人工决策后恢复到目标状态
```

规则：

- `fix` 只由失败结果进入；修复后回到 `implementation` 或重跑相关阶段，禁止直接跳过验证。
- 简单项目允许合并阶段（如 PRD+拆解+架构、单元与集成测试同轮），但以下门禁不可跳过：用户确认需求、构建成功、测试通过、下载校验、安装/运行验证、发布审批。
- 终端状态：`done`、`blocked`、`cancelled`。
- 完整转换表、状态 JSON schema 见 [references/state-machine.md](references/state-machine.md)。

## 阶段门禁与人工审批点

| 阶段 | 进入下一阶段必须满足 | 人工审批 |
|---|---|---|
| project_init | project.md、DONE 定义、目录结构、初始状态已写入 | 启动目标需用户明确 |
| requirements | 需求清单 + 可测试验收标准，用户确认 | 是 |
| prd | PRD 完整，v1 范围与优先级明确 | 是（重大产品决策） |
| breakdown | 任务树 + 依赖 + 测试映射 | 否 |
| architecture | ADR + 技术选型 + 打包策略通过 | 复杂项目是 |
| ui_ux | 设计规范 + 主要界面稿，用户确认 | 是（外观/交互确认） |
| env_setup | 环境报告 + 依赖可复现 | 系统级安装是 |
| implementation | 代码完成、自测通过、无未解决 TODO | 否 |
| code_review | 审查报告无阻塞项 | 否 |
| build | 构建产物 + 构建元数据（版本/提交/工具版本） | 否 |
| test | 目标测试通过或已记录豁免 | 否（发布前仍总确认） |
| regression | 回归报告与基线对比通过 | 否 |
| download_verify | 来源确认 + 哈希一致 + 签名可信 | 非官方来源是 |
| install | 安装/卸载验证成功 | 系统级安装是 |
| runtime_verify | 启动、核心流程、视觉、异常恢复通过 | 否 |
| perf_optimize | 性能指标达标或明确豁免 | 否 |
| release | 签名、校验和、发布说明、渠道确认 | 是（发布/签名） |
| monitor | 日志、健康检查、反馈渠道就绪 | 否 |
| update_rollback | 升级与回滚路径验证完成 | 是（生产回滚） |

## Manager 执行主循环

1. 读取输入；若项目还没有 `project.md`，运行 `scripts/init_factory.py <project>` 并补齐输入。
2. 循环执行：读取 `state/current.json` → 按当前阶段选择专职 Agent → 分派任务 → Agent 产出报告与产物 → Manager 按上表门禁核验 → 通过则 `scripts/factory_state.py advance <下一阶段> --evidence <证据>`，失败则进入 `fix` 或 `blocked`。
3. 审批点：把待决策问题整理为“选项 + 影响 + 建议”，暂停等待用户，不替用户决定。
4. 结束：到达 `done` 时汇总交付物、验证记录、后续维护/更新选项。

## 专职 Agent 与协作

Manager 调度以下角色（详细定义见 [references/agents.md](references/agents.md)）：

| Agent | 负责阶段 |
|---|---|
| manager-agent | 全部：调度、门禁、审批、审计 |
| requirements-agent | requirements |
| prd-agent | prd |
| architect-agent | architecture |
| uiux-agent | ui_ux |
| devops-agent | env_setup、download_verify、install |
| coder-agent | implementation、fix |
| reviewer-agent | code_review |
| builder-agent | build |
| tester-agent | test、regression、perf_optimize |
| fixer-agent | fix（诊断与修复） |
| release-agent | release |
| runtime-qa-agent | runtime_verify |
| ops-agent | monitor、update_rollback |

协作规则：

- 每个 Agent 负责指定阶段与目录，交接时输出“任务、输入、约束、期望产出、验收标准、证据”交接文件。
- 无依赖的工作可并行（如独立测试套件、无依赖模块）；共享文件串行化，合并冲突由 coder-agent 处理。
- 状态更新只能由 Manager 或显式授权的 Agent 通过 `scripts/factory_state.py` 执行，防止状态漂移。
- 多 Agent 工具可用时优先使用；不可用时按阶段顺序执行，每个阶段一份任务文件。

## 工具调用策略

- 本机操作：优先使用现有工具；Windows 系统查询、进程、安装用 PowerShell；写操作先说明影响。
- 环境安装：优先 winget 用户级或便携版本；系统级、改动 PATH/服务/注册表/防火墙的安装必须审批；记录安装命令与版本。
- 浏览器下载：只访问用户确认的官方来源；下载后用 `Get-FileHash` 与官方校验和比对，用 `Get-AuthenticodeSignature` 验证签名；哈希或签名不一致立即停止。
- 真机与视觉验证：通过进程、窗口、日志、截图、退出码验证；每一步截图留证；桌面 UI 自动化仅在确有工具且风险可控时使用。
- 测试：使用项目已有测试框架；失败先复现最小用例，再跑相关子集，最后全量回归。
- 发布/监控：签名、上传、发布、推送更新全部人工审批；监控只读，发现问题进入修复流程。

## 安全边界

- 不执行 `Remove-Item -Recurse`、`git reset --hard`、格式化、清空数据等破坏性命令，除非用户明确批准。
- 不绕过沙箱、UAC、SmartScreen；不静默降级安全设置。
- 不把密钥、口令、证书私钥写入日志、报告或状态文件；使用环境变量或系统凭据管理器。
- 不自动发布、签名、上传或向真实用户推送更新。
- 不访问用户未授权的第三方账号、生产系统或外部服务。
- 不确定影响时，停在 `blocked` 并给出风险说明，而不是继续执行。

## 失败诊断、重试与恢复

- 流程：收集证据 → 分类（代码缺陷/环境问题/flaky 测试/需求不清/工具故障）→ 根因 → 最小修复 → 重测。
- 每个失败门禁最多自动修复 3 次；flaky 测试最多重跑 2 次；超过上限进入 `blocked`，附失败摘要与建议。
- 不静默跳过门禁；门禁确实不适用时，记录豁免理由并经用户或 Manager 批准。
- 版本回滚：发布前保留上一版本产物与状态快照；`update_rollback` 必须先验证回滚路径再上线。

## 日志与审计

- `logs/audit.jsonl` 每行一个 JSON 事件：`ts`、`stage`、`action`、`actor`、`result`、`evidence`、`artifacts`、`retry`。
- `state/current.json` 是唯一当前状态源；阶段推进统一通过 `scripts/factory_state.py` 完成。
- 关键门禁必须附 `evidence`（报告/截图/日志路径），否则视为未通过。
- 每个阶段结束可提交一次 git 记录，提交信息包含阶段名与状态 ID。

## 开始使用

```text
$windows-software-factory
请按完整 Windows 软件工厂流程开发并发布 XXX，目标是 Windows 10/11 x64，交付 EXE 安装包。
```

然后按“Manager 执行主循环”执行。新项目初始化：

```text
python scripts/init_factory.py C:\path\to\project --name "My App"
python scripts/factory_state.py C:\path\to\project show
```

## 参考文件

- [references/stages.md](references/stages.md)：21 个阶段逐项任务清单、验收标准、工具指引；执行时先读当前阶段小节。
- [references/windows-runtime.md](references/windows-runtime.md)：Windows 下载/哈希/签名/安装/真机/视觉验证的 PowerShell 配方。
- [references/agents.md](references/agents.md)：Manager 与专职 Agent 的角色、提示词、交接契约。
- [references/state-machine.md](references/state-machine.md)：完整转换表、状态 JSON schema、重试/回滚规则。
