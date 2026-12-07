# 安全说明

PiPie 是单文件、无服务端的桌面程序，但它会**自动下载并替换自己的 exe**，也会读取剪贴板、建立全盘文件名索引，所以这几件事的边界写在这里。

## 报告漏洞

- 请走 **GitHub 的私密报告**：本仓库 `Security` → `Report a vulnerability`（GitHub Security Advisories）。不要先开公开 issue 贴复现细节。
- 如果这个入口不可用，可以开一个 issue 只说明「需要私下联系」，不要写利用方式、样本或受影响路径。
- 单人维护，不承诺固定时限；确认后会先在私密渠道回复，修复发布后再公开。

支持范围：只对**最新 release** 提供安全修复。1.0.0 ~ 1.0.2 是 PolyForm Noncommercial 时期的版本，不再维护。

## 自动更新与校验

- 更新由 GitHub Releases 为主源、Gitee 公开发布仓（`pipie-releases`）为备用源。
- 下载完成后，用 `SHA256SUMS` 校验 exe，不一致直接拒绝；备用源走同一套校验。
- 校验通过后，程序以 `PiPie.exe --apply-update <new> <old> <pid>` 起一个 updater 子进程替换 exe，然后重启。

**已知局限（请按此评估风险）**：

1. `SHA256SUMS` 和 exe 来自**同一次 release**，同源校验只能防传输损坏和镜像串版本，**不能**抵御仓库或发布账号被攻破。目前没有代码签名，也没有独立的签名校验。
2. 二进制未签名，首次运行会有 SmartScreen 提示；只应从本仓库 Releases 或上面那个 Gitee 发布仓下载，不要用第三方转载的 exe。
3. 在意供应链风险的场景，请从源码自行构建（见 README「从源码构建」），或固定使用某个版本、关掉自动更新。

## 本地数据

全部在本机，没有账号、没有遥测、没有云端同步。

| 内容 | 位置 | 说明 |
| --- | --- | --- |
| 设置 | `%APPDATA%\PiPie\settings.ini` | 固定应用的路径、网址、各开关 |
| 剪贴板历史 | `%APPDATA%\PiPie\clipstore.txt` | **明文**保存最近 60 条文字/文件条目；图片另存为 `.dib` 文件 |
| 便签 | `%APPDATA%\PiPie\notes.txt` | 明文，含所有页 |
| 文件索引 | `%APPDATA%\PiPie\idx\files.idx` | 文件名、目录名、大小、修改时间 |
| 正文索引 | `%APPDATA%\PiPie\idx\body.idx` | **从文档里抽取的正文**，用于内容搜索 |
| 日志 | `%LOCALAPPDATA%\PiPie\logs\` | 可能含窗口标题、窗口类名、进程路径、检索词 |

- 剪贴板监听、便签、检索都可以在设置页关掉；关掉后对应的存储不再写入。
- 日志只用于排查问题，按 1MB 滚动。贴日志到公开 issue 前请自行删掉路径、窗口标题等个人信息。

## 联网行为

只在下面几种情况发起请求：

- 检查更新：GitHub API（或 Gitee raw 的 `version.txt`、`NOTES.txt`）。
- 下载更新：Release 资产地址。
- 你在环里放了网址条目时：抓该站点的 favicon；需要时抓网页 `<title>` 作为条目名。
- 你自己点开的网址：交给系统默认浏览器。

不会上传剪贴板、便签、索引、日志或任何使用数据。

## 依赖

第三方 crate 的漏洞请同时提给上游。本项目直接依赖 `windows`、`pinyin`（拼音词典）、`pdf-extract`、`flate2`、`gif` 等，版本见 `Cargo.lock`。
