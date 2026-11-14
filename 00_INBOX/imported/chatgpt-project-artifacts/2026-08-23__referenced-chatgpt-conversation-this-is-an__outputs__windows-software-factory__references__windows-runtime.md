# Windows 真机操作配方

本文件给出 Windows 环境下可复用的 PowerShell 操作方式。只读查询可以直接执行；安装、卸载、注册表、服务、防火墙等写操作必须符合 SKILL.md 的安全边界，先说明影响再执行。

## 环境检查

优先运行技能自带的 `scripts/check_windows_env.ps1`。手工检查常用命令：

```powershell
# 系统版本与架构
Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture
$env:PROCESSOR_ARCHITECTURE

# 工具链是否可用及版本
Get-Command git, winget, dotnet, node, python, cmake -ErrorAction SilentlyContinue |
  Select-Object Name, Source, Version
```

环境报告必须包含：OS 版本/内部版本号、架构、内存、磁盘剩余、工具链版本、PATH 相关项。报告写入 `reports/env-report.json`。

## 下载与完整性校验

```powershell
$url = "https://example.com/app/setup.exe"
$out = "C:\temp\setup.exe"

# 下载（不要禁用 TLS 校验）
$ProgressPreference = 'SilentlyContinue'
Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing

# 官方 SHA-256 比对
Get-FileHash -Path $out -Algorithm SHA256 | Select-Object Hash, Path

# Authenticode 签名验证
Get-AuthenticodeSignature -FilePath $out |
  Select-Object Status, StatusMessage, @{n='Signer';e={$_.SignerCertificate.Subject}}
```

判定规则：

- 下载前确认来源是用户批准的官方地址，记录 URL 与时间。
- 哈希不一致、签名不可信或发布者与官方不符：停止，删除文件，进入 `blocked`。
- 不要在日志中记录下载账号、Token 或证书私钥。

## 解压

```powershell
$zip = "C:\temp\app-portable.zip"
$dest = "C:\temp\app-extract"

# 先列出条目，确认没有路径穿越和意外文件
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::OpenRead($zip).Entries |
  Select-Object -ExpandProperty FullName

Expand-Archive -Path $zip -DestinationPath $dest -Force
```

解压后核对期望文件列表，检查产物版本号与构建元数据。

## 安装与卸载

MSI 静默安装：

```powershell
$log = "C:\temp\install.log"
$proc = Start-Process msiexec.exe -ArgumentList '/i','app.msi','/qn','/norestart',"/l*v `"$log`"" -Wait -PassThru
$proc.ExitCode
```

Inno Setup 类 EXE 静默安装：

```powershell
Start-Process .\setup.exe -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/LOG=C:\temp\setup.log' -Wait -PassThru
```

MSIX（用户级）：

```powershell
Add-AppxPackage -Path .\app.msix
```

卸载验证：

```powershell
# 通过 winget / 包管理卸载
winget uninstall --id Publisher.AppName --silent

# 检查安装记录与残留
Get-ItemProperty 'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*','HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\*' -ErrorAction SilentlyContinue |
  Where-Object DisplayName -like '*AppName*' | Select-Object DisplayName, InstallLocation, UninstallString
```

安装验证要点：

- 记录安装命令、退出码、安装日志。
- 验证文件位置、快捷方式、注册表项、依赖组件（VC++、.NET、WebView2 等）。
- 优先用户级安装；系统级安装（Program Files、HKLM、服务、防火墙）必须先审批。

## 启动、进程与退出码

```powershell
# 启动并等待，获取退出码
$p = Start-Process -FilePath "C:\Program Files\AppName\app.exe" -PassThru -Wait
$p.ExitCode

# 检查进程与主窗口标题
Get-Process app* -ErrorAction SilentlyContinue |
  Select-Object Id, ProcessName, MainWindowTitle, Responding

# 结束测试进程（只对本次验证启动的进程执行）
Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
```

运行验证记录：启动时间、进程是否存活、窗口是否出现、退出码、截图路径、错误日志路径。

## 日志、事件与崩溃证据

```powershell
# 应用程序事件日志中与产品相关的错误
Get-WinEvent -LogName Application -MaxEvents 200 -ErrorAction SilentlyContinue |
  Where-Object { $_.ProviderName -match 'Application Error|.NET Runtime|AppName' } |
  Select-Object TimeCreated, ProviderName, Id, LevelDisplayName, Message

# WER 报告与崩溃转储
Get-ChildItem 'C:\ProgramData\Microsoft\Windows\WER\ReportArchive' -ErrorAction SilentlyContinue |
  Where-Object Name -like '*AppName*' | Select-Object FullName, LastWriteTime
Get-ChildItem "$env:LOCALAPPDATA\CrashDumps" -ErrorAction SilentlyContinue |
  Where-Object Name -like '*AppName*' | Select-Object FullName, Length, LastWriteTime
```

出现崩溃时，先收集这些证据再进入 `fix`，不要直接改代码。

## 视觉验证

视觉验证遵循以下顺序：

1. 启动应用并确认窗口存在、前台。
2. 截取主要界面，检查布局重叠、文字截断、模糊、错位、缺资源。
3. 依次验证关键状态：正常、加载、空数据、错误、长文本、DPI 缩放（如 150%）。
4. 桌面 UI 自动化仅在工具可用且风险可控时使用（如 Windows UI Automation、pywinauto、WinAppDriver）；每一步留截图。
5. 截图统一存到 `reports/visual/`，文件名包含阶段与场景。

## 兼容性检查

- 在目标矩阵中记录每个 OS 版本/架构组合的结果：启动、安装、核心流程、退出。
- 注意 `%LOCALAPPDATA%` 与 `%PROGRAMFILES%`、x64 与 ARM64 原生运行、.NET Framework 与 .NET Core 并存、长路径与中文路径。
- 每个组合的失败都要有证据，未覆盖的组合写入豁免说明。

## 更新与回滚

```powershell
# 检查已安装版本
(Get-Item "C:\Program Files\AppName\app.exe").VersionInfo.ProductVersion

# 更新前备份版本信息与关键数据目录
Copy-Item "$env:LOCALAPPDATA\AppName" "C:\temp\app-backup" -Recurse

# 安装新版本后确认版本号与启动
```

回滚验证至少包括：旧版产物仍存在、数据未损坏、卸载新版后可安装旧版并正常启动。

## 安全边界

- 不执行 `Remove-Item -Recurse` 清理安装目录，除非用户明确批准并已备份。
- 不修改注册表、服务、防火墙、组策略或安全软件设置，除非属于本任务必需且已审批。
- 不绕过 SmartScreen、UAC、杀毒软件；出现拦截时记录证据并询问用户。
- 不把管理员凭据、下载账号、签名证书私钥写入脚本、日志或状态文件。
