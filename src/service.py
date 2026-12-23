#!/usr/bin/env python3
import json
import re
import socket
import subprocess
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
FHS_LEDGER = Path.home() / "fhs_master_root" / "mnt" / "chip_ledgers" / "net_control_telemetry.json"

def probe_port(host: str, port: int, timeout: float = 0.25) -> str:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(timeout)
        return "UP" if sock.connect_ex((host, port)) == 0 else "DOWN"

def scan_listening_ports() -> list:
    ports = []
    try:
        out = subprocess.check_output(["ss", "-tulpnH"], text=True, stderr=subprocess.DEVNULL)
        for line in out.strip().splitlines():
            parts = line.split()
            if len(parts) >= 5:
                proto = parts[0]
                state = parts[1]
                local_addr = parts[4]
                proc_match = re.search(r'users:\(\("([^"]+)",pid=(\d+)', line)
                process_name = proc_match.group(1) if proc_match else "system/unknown"
                pid = int(proc_match.group(2)) if proc_match else None
                ports.append({
                    "protocol": proto,
                    "state": state,
                    "local_address": local_addr,
                    "process": process_name,
                    "pid": pid
                })
    except Exception as exc:
        ports.append({"error": str(exc)})
    return ports

def get_interfaces() -> list:
    interfaces = []
    try:
        out = subprocess.check_output(["ip", "-brief", "addr"], text=True, stderr=subprocess.DEVNULL)
        for line in out.strip().splitlines():
            parts = line.split()
            if len(parts) >= 2:
                interfaces.append({
                    "interface": parts[0],
                    "state": parts[1],
                    "addresses": parts[2:] if len(parts) > 2 else []
                })
    except Exception as exc:
        interfaces.append({"error": str(exc)})
    return interfaces

def get_status() -> dict:
    app_cfg = json.loads((BASE / "config" / "app.json").read_text(encoding="utf-8"))
    ep_cfg = json.loads((BASE / "config" / "endpoints.json").read_text(encoding="utf-8"))

    service_health = []
    for svc in ep_cfg.get("rkm_services", []):
        status = probe_port(svc["host"], svc["port"])
        service_health.append({
            "name": svc["name"],
            "endpoint": f"{svc['host']}:{svc['port']}",
            "status": status
        })

    payload = {
        "project_id": app_cfg["project_id"],
        "name": app_cfg["name"],
        "status": "ONLINE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "rkm_service_probes": service_health,
        "network_interfaces": get_interfaces(),
        "listening_sockets": scan_listening_ports()
    }

    try:
        FHS_LEDGER.parent.mkdir(parents=True, exist_ok=True)
        FHS_LEDGER.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except Exception:
        pass

    return payload

if __name__ == "__main__":
    print(json.dumps(get_status(), indent=2))
