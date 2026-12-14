# RKM Net-Control

![Release](https://shields.io)
![Python](https://shields.io)
![Extension](https://shields.io)
![Platform](https://shields.io)

Standalone network diagnostic, port visibility, and endpoint probe service decoupled from `~/fhs_master_root`, paired with a Manifest V3 ChromeOS companion extension.

---

## Quick Start

### 1. Run the Backend Telemetry Server (Port `8090`)
```bash
python3 ~/Mjunior/Projects/rkm-net-control/app.py
```
Open **`http://localhost:8090`** in ChromeOS to view the live Nord-themed dashboard.

### 2. Load the ChromeOS Companion Extension
1. Open **`chrome://extensions`** and enable **Developer mode**.
2. Click **Load unpacked** and select `~/Mjunior/Projects/rkm-net-control/extension`.

---

## API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/network/summary` | Returns container interfaces (`ip`), listening ports (`ss`), and HTTP reachability checks. |
| `GET` | `/api/network/probe?url=<target>` | Runs an on-demand reachability and latency check against any URL. |
