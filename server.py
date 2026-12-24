"""netprobe 可视化页面后端服务。

纯标准库实现，无需额外依赖。后端直接调用 netprobe 各模块，通过 HTTP 暴露接口。
启动：python server.py [端口]   (默认 8765)
"""

from __future__ import annotations

import json
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from netprobe import dns, http_probe, iface, latency, scanner

HOST = "0.0.0.0"


def run_scan(host: str, ports: str, timeout: float, workers: int) -> dict:
    try:
        port_list = scanner.parse_ports(ports)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    results = scanner.scan(host, port_list, timeout=timeout, workers=workers)
    return {
        "ok": True,
        "host": host,
        "total": len(port_list),
        "open": len([r for r in results if r.open]),
        "results": [
            {"port": r.port, "open": r.open, "service": r.service, "banner": r.banner}
            for r in results
        ],
    }


def run_ping(host: str, port: int, count: int, timeout: float) -> dict:
    result = latency.tcp_ping(host, port, count, timeout)
    return {
        "ok": True,
        "host": result.host,
        "port": result.port,
        "sent": result.sent,
        "received": result.received,
        "loss": round(result.loss, 2),
        "min_ms": round(result.min_ms, 2),
        "avg_ms": round(result.avg_ms, 2),
        "max_ms": round(result.max_ms, 2),
        "jitter_ms": round(result.jitter_ms, 2),
    }


def run_dns(domain: str, rtype: str, server: str) -> dict:
    try:
        records = dns.query(domain, rtype, server or None)
    except (OSError, KeyError, ValueError) as exc:
        return {"ok": False, "error": str(exc)}
    return {
        "ok": True,
        "domain": domain,
        "type": rtype,
        "records": [
            {"name": r.name, "type": r.rtype, "ttl": r.ttl, "value": r.value}
            for r in records
        ],
    }


def run_http(url: str, method: str, timeout: float, insecure: bool) -> dict:
    result = http_probe.probe(url, timeout, method, insecure)
    return {
        "ok": not result.error,
        "url": result.url,
        "status": result.status,
        "reason": result.reason,
        "elapsed_ms": round(result.elapsed_ms, 2),
        "tls": result.tls_version,
        "headers": result.headers,
        "error": result.error,
    }


def run_iface() -> dict:
    info = iface.collect()
    return {
        "ok": True,
        "hostname": info.hostname,
        "addresses": info.addresses,
        "outbound_ip": info.outbound_ip,
        "gateway": info.gateway,
    }


def dispatch(action: str, params: dict) -> dict:
    if action == "scan":
        return run_scan(
            params.get("host", ""),
            params.get("ports", scanner.COMMON_PORTS),
            float(params.get("timeout", 0.8)),
            int(params.get("workers", 64)),
        )
    if action == "ping":
        return run_ping(
            params.get("host", ""),
            int(params.get("port", 80)),
            int(params.get("count", 4)),
            float(params.get("timeout", 1.0)),
        )
    if action == "dns":
        return run_dns(
            params.get("domain", ""),
            params.get("type", "A"),
            params.get("server", ""),
        )
    if action == "http":
        return run_http(
            params.get("url", ""),
            params.get("method", "HEAD"),
            float(params.get("timeout", 3.0)),
            params.get("insecure") == "on",
        )
    if action == "iface":
        return run_iface()
    return {"ok": False, "error": f"未知操作: {action}"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # 精简日志
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code: int, body: str, ctype: str = "application/json"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            with open(INDEX_PATH, "rb") as fh:
                self._send(200, fh.read().decode("utf-8"), "text/html")
            return
        self._send(404, json.dumps({"ok": False, "error": "not found"}))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api":
            self._send(404, json.dumps({"ok": False, "error": "not found"}))
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            self._send(400, json.dumps({"ok": False, "error": f"请求体解析失败: {exc}"}))
            return
        result = dispatch(body.get("action", ""), body.get("params", {}) or {})
        self._send(200, json.dumps(result, ensure_ascii=False))


INDEX_PATH = "index.html"


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = ThreadingHTTPServer((HOST, port), Handler)
    print(f"netprobe 可视化页面已启动: http://127.0.0.1:{port}")
    print("按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
