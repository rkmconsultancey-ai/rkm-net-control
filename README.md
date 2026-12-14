# RKM Net-Control

![Release](https://img.shields.io/github/v/release/rkmconsultancey-ai/rkm-net-control?color=88c0d0&style=flat-square) ![Python](https://img.shields.io/badge/Python-3.11+-a3be8c?style=flat-square&logo=python&logoColor=white) ![Extension](https://img.shields.io/badge/Chrome_Extension-Manifest_V3-ebcb8b?style=flat-square&logo=googlechrome&logoColor=2e3440) ![Platform](https://img.shields.io/badge/Platform-ChromeOS_%7C_Crostini-81a1c1?style=flat-square)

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
