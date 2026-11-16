---
id: SESSION-20261116-muse-protocol-install
status: reviewed
created_by: codex
created_at: 2026-11-16
project: duwqijlk/muse-protocol
---

# 会话总结：muse-protocol 本机安装

## 目标
将 https://github.com/duwqijlk/muse-protocol 安装到 D 盘并完成本地核验。

## 完成
- 同步 AI Super Brain 并读取执行协议与知识库格式。
- 克隆仓库到 D:\\muse-protocol。
- 使用已有 Python 3.12 创建虚拟环境 D:\\muse-protocol\\.venv312。
- 安装 requirements.txt，curl_cffi 版本为 0.17.0。
- 通过 compileall、pip check、核心模块导入检查。
- 直接运行 test_onboarding_smoke.py：6/6 通过。
- 直接运行 test_runner_smoke.py：9/9 通过。

## 当前状态
- 安装完成，项目可进行本地离线运行与测试。
- 该仓库是 CLI 协议客户端，不是常驻 Web 服务。
- example_register.py 运行时会等待 D:\\muse-protocol\\config.json；当前未创建该文件，避免写入占位凭据。

## 限制与下一步
真实注册流程需要填写 config.json，包括邮箱、OTP 来源，可选代理和邀请码；当前没有执行真实注册，也没有写入任何凭据。

## 敏感信息检查
未记录或上传密码、Token、Cookie、私钥或未脱敏日志。
