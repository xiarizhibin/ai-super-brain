# MonitorHub 使用说明

MonitorHub 是这台电脑上已搭建好的「全网商业机会监控台」MVP，覆盖采集、分析、评分、反馈、技能沉淀、审计与仪表盘。默认用本地规则分析，零 API Key 也能跑；配置大模型 Key 后自动升级为「fast 初筛 + deep 深析」分层。

## 启动

```powershell
cd C:\Users\Administrator\Documents\Codex\2026-09-01\ai-1-openclaw-yt-dlp-youtube\monitorhub
python -m app.cli dashboard
```

浏览器打开 `http://127.0.0.1:8765`。

首次使用先初始化；想先看效果可直接生成演示数据：

```powershell
python -m app.cli init
python -m app.cli sample
```

## 接入真实内容

YouTube（已实测可用）：

```powershell
python -m app.cli add-source --type youtube --name "监控频道" --url "https://www.youtube.com/watch?v=视频ID"
python -m app.cli collect --source 1
```

也支持 `ytsearch5:副业`、频道链接、播放列表。RSS、网页、手动导入同样可用：

```powershell
python -m app.cli add-source --type rss --name "资讯" --url "RSS地址"
python -m app.cli add-source --type web --name "文章" --url "网页地址"
python -m app.cli add-source --type manual --name "导入" --url "C:\路径\posts.json"
```

抖音、小红书暂未接官方 API；需要在 Chrome 安装 OpenCLI 扩展并登录后，用只读采集器，或先按字段手动导入公开内容。

## 界面功能

- 总览：平台分布、得分分布、高分机会
- 内容库：搜索、平台/评分/反馈筛选、分页，点击任意内容查看四维拆解、关键信号、利润估算并标记反馈
- 数据源：添加/查看采集源与最近错误
- 技能库：把成功流程保存成 Markdown Skill，供后续复用
- 审计日志：采集、分析、反馈等全部操作留痕

## 常见命令

```powershell
python -m app.cli status
python -m app.cli pipeline            # 采集 + 分析一次
python -m app.cli analyze --post-ids 1,2
python -m app.cli feedback --post-id 1 --verdict verified --note "备注"
python -m app.cli run --interval 30   # 每 30 分钟自动采集 + 仪表盘
```

## 接大模型（可选）

编辑 `monitorhub/config.json`，把 `llm.enabled` 改为 `true`，然后设置环境变量：

```powershell
$env:OPENAI_API_KEY = "你的Key"
```

`base_url` 可换成任何 OpenAI 兼容服务。没有 Key 时系统自动使用本地规则分析，不影响使用。

## 合规提示

只采集公开内容，不爬私信/非公开数据，不突破平台风控，不全文复制原创内容商用。所有操作都有审计日志，请在实际生产使用前补充平台授权与内容使用评估。
