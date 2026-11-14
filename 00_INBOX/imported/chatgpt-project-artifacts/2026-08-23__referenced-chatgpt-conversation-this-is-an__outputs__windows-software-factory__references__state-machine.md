# 状态机完整定义

本文件是 `windows-software-factory` 状态机的权威定义，与 `scripts/factory_state.py` 的转换表保持一致。

## 状态清单

```text
project_init, requirements, prd, breakdown, architecture, ui_ux,
env_setup, implementation, code_review, build, test, fix, regression,
download_verify, install, runtime_verify, perf_optimize, release,
monitor, update_rollback
```

终端状态：`done`、`blocked`、`cancelled`。

## 转换表

| 从 | 到 | 条件 |
|---|---|---|
| project_init | requirements | project.md、DONE 定义、初始状态已写入 |
| requirements | prd | 需求清单 + 验收标准 + 用户确认 |
| prd | breakdown | PRD 批准，v1 范围明确 |
| breakdown | architecture | 任务树 + 依赖 + 测试映射完成 |
| architecture | ui_ux | ADR/技术选型通过 |
| ui_ux | env_setup | 设计规范 + 界面稿确认 |
| env_setup | implementation | 环境报告通过、依赖可复现 |
| implementation | code_review | 代码完成、自测通过、无未解决 TODO |
| code_review | build | 审查无阻塞项 |
| build | test | 构建成功且产物完整 |
| test | regression | 目标测试通过或已记录豁免 |
| test | fix | 任一测试失败 |
| fix | implementation | 修复完成，重新实现/验证 |
| fix | code_review | 审查阻塞项已修复，重新审查 |
| fix | test | 测试失败已修复，重新测试 |
| regression | download_verify | 回归报告通过 |
| regression | fix | 回归失败 |
| download_verify | install | 来源、哈希、签名全部通过 |
| install | runtime_verify | 安装/卸载验证通过 |
| install | fix | 安装包缺陷需修复 |
| runtime_verify | perf_optimize | 启动、核心流程、视觉、异常恢复通过 |
| runtime_verify | fix | 运行缺陷 |
| runtime_verify | install | 需要重新安装验证 |
| perf_optimize | release | 性能达标或豁免 |
| perf_optimize | fix | 性能问题需修复 |
| release | monitor | 发布完成且用户批准 |
| release | update_rollback | 进入新版本更新流程 |
| release | fix | 发布前发现缺陷 |
| monitor | done | 验收通过，任务关闭 |
| monitor | fix | 运行期发现 Bug |
| monitor | update_rollback | 发布新版本或触发回滚 |
| update_rollback | monitor | 更新成功或回滚完成 |
| update_rollback | fix | 更新/回滚过程发现缺陷 |
| 任意状态 | blocked | 需要人工决策、审批、或不可恢复错误 |
| 任意状态 | cancelled | 用户取消 |
| blocked | 任意非终端状态 | 用户决策后恢复 |

`scripts/factory_state.py` 使用相同转换表；不在表中的推进会被拒绝。

## 状态 JSON schema

`state/current.json` 是唯一当前状态源：

```json
{
  "schema_version": 1,
  "project": "example-app",
  "current_stage": "project_init",
  "status": "in_progress",
  "version": "0.1.0",
  "created_at": "2026-01-01T00:00:00+00:00",
  "updated_at": "2026-01-01T00:00:00+00:00",
  "gates": {
    "project_init": { "passed": false, "evidence": [] },
    "requirements": { "passed": false, "evidence": [] },
    "prd": { "passed": false, "evidence": [] },
    "breakdown": { "passed": false, "evidence": [] },
    "architecture": { "passed": false, "evidence": [] },
    "ui_ux": { "passed": false, "evidence": [] },
    "env_setup": { "passed": false, "evidence": [] },
    "implementation": { "passed": false, "evidence": [] },
    "code_review": { "passed": false, "evidence": [] },
    "build": { "passed": false, "evidence": [] },
    "test": { "passed": false, "evidence": [] },
    "fix": { "passed": false, "evidence": [] },
    "regression": { "passed": false, "evidence": [] },
    "download_verify": { "passed": false, "evidence": [] },
    "install": { "passed": false, "evidence": [] },
    "runtime_verify": { "passed": false, "evidence": [] },
    "perf_optimize": { "passed": false, "evidence": [] },
    "release": { "passed": false, "evidence": [] },
    "monitor": { "passed": false, "evidence": [] },
    "update_rollback": { "passed": false, "evidence": [] }
  },
  "approvals": [
    {
      "id": "approval-001",
      "stage": "requirements",
      "question": "确认需求清单与优先级？",
      "status": "pending",
      "options": []
    }
  ],
  "retry": {
    "stage": null,
    "attempts": 0,
    "max_attempts": 3
  },
  "artifacts": {}
}
```

模板见 [../assets/state.template.json](../assets/state.template.json)。

## 门禁证据

每个 `gates.<stage>.evidence` 至少包含：

```json
[
  {
    "ts": "2026-01-01T00:00:00+00:00",
    "evidence_type": "report",
    "path": "reports/test-report.md",
    "summary": "单元/集成/E2E 全部通过"
  }
]
```

关键门禁必须附报告、截图或日志路径；纯文字描述不算证据。

## 重试与回滚规则

- 每个失败门禁最多自动修复 3 次；`fix` 返回 `implementation` 或原失败阶段时 `attempts` 递增。
- flaky 测试最多重跑 2 次；重跑后仍失败按真失败处理。
- 达到上限：Manager 将状态置为 `blocked`，附失败摘要、尝试记录、建议。
- 回滚：发布前保留上一版本产物；`update_rollback` 必须验证升级与回滚两条路径。
- 任何阶段推进前，`scripts/factory_state.py` 会把旧状态写入 `state/history.json`，保证可追溯。

## 使用示例

```text
# 查看当前状态
python scripts/factory_state.py C:\projects\my-app show

# 需求确认后推进
python scripts/factory_state.py C:\projects\my-app advance prd --evidence "reports/requirements-confirmed.md"

# 记录一次人工审批
python scripts/factory_state.py C:\projects\my-app log --actor human --action approve --result ok --details "批准 PRD v1"

# 失败后进入修复
python scripts/factory_state.py C:\projects\my-app advance fix --evidence "reports/test-failures.md"

# 生成快照
python scripts/factory_state.py C:\projects\my-app snapshot
```
