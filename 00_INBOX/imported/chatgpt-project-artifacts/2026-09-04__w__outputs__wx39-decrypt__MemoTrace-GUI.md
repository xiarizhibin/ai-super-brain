# MemoTrace/WeChatMsg 本地聊天界面

选用的工具是 GitHub 上微信聊天记录工具中使用量最高的
`LC044/WeChatMsg`（约 42k stars）同源的 PC 端界面版本。
原仓库已停止发布，因此本机使用的是保留完整界面的 GitHub fork：
`wo1261931780/fork-WeChatMsg`，入口为 `main_pc.py`。

## 启动

双击：

`04-open-memotrace.cmd`

也可以手动运行：

```powershell
cd E:\codex\2026-09-04\w\work\WeChatMsg-fork
E:\codex\2026-09-04\w\work\memotrace-venv\Scripts\pythonw.exe main_pc.py
```

## 数据来源

界面直接读取已解密的明文库，不再重复解密：

- `MSG.db`：63.9 万条消息，由 `MSG0.db` 至 `MSG16.db` 合并而来
- `MicroMsg.db`：联系人/群聊
- `Misc.db`、`HardLink*.db`、`MediaMSG.db`：头像与媒体

数据文件通过 NTFS 硬链接指向：

`outputs\wx39-decrypt\decrypted`

## 更新明文库后

关闭界面窗口后，重新运行一次数据整理脚本即可刷新界面数据目录：

```powershell
python E:\codex\2026-09-04\w\work\memotrace-prepare.py
```
