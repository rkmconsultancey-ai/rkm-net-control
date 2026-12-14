#!/usr/bin/env python3
import json
import os
import socket
import subprocess
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "network_targets.json"
INDEX_PATH = BASE_DIR / "index.html"


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def get_interfaces():
    try:
        out = subprocess.check_output(["ip", "-j", "addr"], text=True)
        raw = json.loads(out)
        interfaces = []
        for iface in raw:
            name = iface.get("ifname", "unknown")
            state = iface.get("operstate", "UNKNOWN")
            addrs = []
            for info in iface.get("addr_info", []):
                ip = info.get("local")
                family = info.get("family")
                prefix = info.get("prefixlen")
                if ip:
                    is_loop = ip.startswith("127.") or ip == "::1"
                    scope = "LOCAL (Loopback)" if is_loop else "PRIVATE (LAN/Container)"
                    addrs.append({"ip": f"{ip}/{prefix}", "family": family, "scope": scope})
            interfaces.append({"name": name, "state": state, "addresses": addrs})
        return interfaces
    except Exception as e:
        return [{"error": str(e)}]


def get_listening_ports():
    try:
        out = subprocess.check_output(["ss", "-tulnH"], text=True)
        ports = []
        for line in out.strip().splitlines():
            parts = line.split()
            if len(parts) >= 5:
                proto = parts[0]
                local_addr = parts[4]
                host, port = local_addr.rsplit(":", 1) if ":" in local_addr else (local_addr, "?")
                if host in ("127.0.0.1", "[::1]", "::1"):
                    exposure = "LOCAL_ONLY"
                elif host in ("0.0.0.0", "*", "[::]", "::"):
                    exposure = "OPEN_BRIDGE"
                else:
                    exposure = "SPECIFIC_IP"
                ports.append({
                    "protocol": proto.upper(),
                    "bind_address": host,
                    "port": port,
                    "exposure": exposure
                })
        return sorted(ports, key=lambda x: int(x["port"]) if x["port"].isdigit() else 99999)
    except Exception as e:
        return [{"error": str(e)}]


def check_target(target):
    url = target["url"]
    headers = {"User-Agent": "RKM-Net-Control/1.0"}
    auth_env = target.get("auth_env")
    if auth_env:
        token = os.environ.get(auth_env, "").strip()
        if token:
            headers["Authorization"] = f"Bearer {token}"

    start = time.perf_counter()
    try:
        req = urllib.request.Request(url, headers=headers, method="GET")
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            return {
                "name": target["name"],
                "scope": target["scope"],
                "url": url,
                "online": True,
                "status_code": resp.status,
                "latency_ms": latency_ms
            }
    except urllib.error.HTTPError as e:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "name": target["name"],
            "scope": target["scope"],
            "url": url,
            "online": True,
            "status_code": e.code,
            "latency_ms": latency_ms,
            "note": e.reason
        }
    except Exception as e:
        latency_ms = round((time.perf_counter() - start) * 1000, 1)
        return {
            "name": target["name"],
            "scope": target["scope"],
            "url": url,
            "online": False,
            "status_code": None,
            "latency_ms": latency_ms,
            "note": str(e)
        }


class NetControlHandler(BaseHTTPRequestHandler):
    def send_json(self, payload, status=200):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            content = INDEX_PATH.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if parsed.path == "/api/network/summary":
            cfg = load_config()
            results = [check_target(t) for t in cfg.get("targets", [])]
            self.send_json({
                "hostname": socket.gethostname(),
                "interfaces": get_interfaces(),
                "listening_ports": get_listening_ports(),
                "service_checks": results
            })
            return

        if parsed.path == "/api/network/probe":
            qs = parse_qs(parsed.query)
            target_url = qs.get("url", [""])[0].strip()
            if not target_url.startswith(("http://", "https://")):
                self.send_json({"error": "Provide a valid http:// or https:// URL"}, 400)
                return
            res = check_target({"name": "Custom Probe", "scope": "CUSTOM", "url": target_url})
            self.send_json(res)
            return

        self.send_json({"error": "Not found"}, 404)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    cfg = load_config()
    host = cfg.get("bind_host", "0.0.0.0")
    port = int(cfg.get("port", 8090))
    server = ThreadingHTTPServer((host, port), NetControlHandler)
    print(f"[RKM Net-Control] Running on http://{host}:{port}")
    server.serve_forever()
