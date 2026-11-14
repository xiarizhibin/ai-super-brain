# 微信 3.9 数据库解密工具

目标：微信 Windows 3.9.12.55，账号目录 `C:\Users\Administrator\Documents\WeChat Files\Forgotten007`。

## 使用步骤

1. 保持微信已启动并登录。
2. 双击 `01-extract-key.cmd`，同意管理员权限（UAC）。
3. 脚本会从微信内存提取数据库密钥，并把密钥保存到 `key.txt`。
4. 为了让最新聊天记录进入主数据库，建议完全退出微信后再双击 `02-decrypt.cmd`。
5. 解密后的普通 SQLite 数据库会输出到 `decrypted\` 目录，结构与原 `Msg` 目录一致。

`03-one-click.cmd` 会一步完成取密钥和解密。若微信未关闭导致部分数据库被占用，可先退出微信，再只运行第 2 步。

## 浏览器检索

1. 双击 `start-viewer.cmd`。
2. 浏览器打开 `http://127.0.0.1:8765`。
3. 可按日期范围、关键词、联系人/群聊检索聊天记录。
4. 语音消息会自动转成 WAV 并在页面上显示播放按钮。

首次启动时程序会把 `decrypted\` 合并成本地 `chat_index.db` 索引，之后查询不需要微信或网络。
语音首次播放时会在 `voice_cache\` 生成对应 WAV，之后直接读取缓存。

## 命令行用法

```bat
wxdump.exe key -pid 18060 -data-dir "C:\Users\Administrator\Documents\WeChat Files\Forgotten007"
wxdump.exe decrypt -key <64位hex密钥> -data-dir "C:\Users\Administrator\Documents\WeChat Files\Forgotten007" -output decrypted
```

取密钥需要能读取微信进程内存的权限，因此必须以管理员身份运行。解密数据库不需要管理员权限。

## 说明

- 工具只处理本机这份微信自己的数据，不会联网上传。
- 主要聊天数据在 `Msg\Multi\MSG*.db`，联系人等信息在 `MicroMsg.db`，解密后可用 DB Browser for SQLite 等工具打开。
- 源码取自 `xinyao27/wechat-log` 的 3.x 解密逻辑，本项目只是本地封装，仅用于自己的数据备份与学习。
