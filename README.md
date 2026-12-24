# netprobe-web

`netprobe` 网络诊断工具的可视化 Web 页面。纯 Python 标准库后端 + 单文件前端，浏览器点点就能用。

## 功能

| 卡片 | 说明 |
|---|---|
| 网卡信息 | 主机名、网卡地址、出口 IP、默认网关 |
| 端口扫描 | 目标主机 + 端口列表，返回开放端口、服务与 banner |
| 延迟探测 | TCP 握手 RTT：最小/平均/最大/抖动、丢包率 |
| DNS 查询 | A/AAAA/CNAME/MX/NS/TXT/SOA，可指定 DNS 服务器 |
| HTTP 探测 | 状态码、耗时、TLS 信息、响应头 |

## 快速开始

1. 安装依赖项目（本Web服务直接调用 `netprobe` 模块）：
   ```bash
   pip install -e ../netprobe
   ```
2. 启动服务：
   ```bash
   python server.py 8765
   ```
3. 浏览器打开 `http://127.0.0.1:8765`

## Windows 便捷使用

| 文件 | 用途 |
|---|---|
| `netprobe-web.bat` | 桌面启动器：自动启动服务并打开浏览器（服务已在运行则直接打开） |
| `netprobe-web-autostart.bat` | 静默启动服务，不弹浏览器；可加入开机自启 |

快捷方式里的 Python 路径按本机环境写死，换机器请修改 `set PY=` 与 `set DIR=`。

## API

`POST /api`，JSON 请求体 `{"action": "...", "params": {...}}`，`action` 取值：`iface` / `scan` / `ping` / `dns` / `http`。
`GET /api` 返回可用 action 列表。

## 相关项目

- [wuu-li/netprobe](https://github.com/wuu-li/netprobe) — 命令行版核心工具
