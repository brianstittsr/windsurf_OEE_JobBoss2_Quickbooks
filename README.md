
# Omniverse JobBOSS² + QuickBooks + OEE Dashboard

This package contains:
- An **Omniverse Kit Extension** that visualizes JobBOSS², QuickBooks, and OEE data in a 3D dashboard with Okuma and Doosan CNC machines.
- **N8N Middleware Workflows** for ETL pipelines between JobBOSS² API, QuickBooks API, and OEE data sources.

---

## 1. Omniverse Kit Extension Setup

### Prerequisites
- NVIDIA Omniverse Kit (or Create/Code) installed.
- Python 3.7+ (used by Omniverse Kit).
- A running **Nucleus server** (optional, for multi-user collaboration).

### Steps
1. Extract the `omniverse_jobboss_dashboard_with_n8n.zip` file.
2. Copy the folder `omniverse_extension` into your Omniverse extensions directory:
   - On Windows: `C:\Users\<user>\.nvidia-omniverse\kit\exts`
   - On Linux/Mac: `~/.nvidia-omniverse/kit/exts`
3. Launch Omniverse Kit.
4. Open the **Extension Manager** (Window → Extensions).
5. Enable the extension `JobBOSS² + QuickBooks + OEE Dashboard`.
6. The dashboard will appear as a new window called **Smart Shop Dashboard**.

---

## 2. N8N Middleware Setup

The `n8n_middleware` folder contains `workflow.json`, which defines an ETL pipeline:
- Pulls **job data** from JobBOSS² API.
- Pulls **accounting data** from QuickBooks API.
- Collects **OEE data** from MQTT topics.
- Aggregates data and sends it to the Omniverse Kit API.

### Steps
1. Install **N8N**:
   ```bash
   npm install -g n8n
   ```
   or use Docker:
   ```bash
   docker run -it --rm      -p 5678:5678      -v ~/.n8n:/home/node/.n8n n8nio/n8n
   ```
2. Import the workflow:
   - Open the N8N dashboard (http://localhost:5678).
   - Import `n8n_middleware/workflow.json`.
3. Configure API credentials:
   - JobBOSS² API token.
   - QuickBooks OAuth2 keys (Client ID/Secret, Refresh Token).
   - MQTT broker details.
4. Activate the workflow. Data will now be pushed to Omniverse's API endpoint (`http://omniverse.local/api/dashboard`).

---

## 3. Customizing the Dashboard
- Update the `ext.py` file in `omniverse_extension` to connect to real ETL data instead of mock data.
- Replace the thumbnails in `thumbnails/` with actual images of your machines (PNG or JPG).

---

## 4. Folder Structure
```
omniverse_jobboss_dashboard_with_n8n/
├── omniverse_extension/
│   ├── ext.py
│   ├── extension.toml
│   └── thumbnails/
│       ├── okuma_mu5000v.png
│       ├── okuma_genos_l300.png
│       ├── doosan_dvf_5000.png
│       └── doosan_puma_4100.png
└── n8n_middleware/
    └── workflow.json
```

---

## 5. Next Steps
- Connect the **ETL output** from N8N directly to the Omniverse extension by replacing the `mock_machine_data()` function with REST or WebSocket calls.
- Extend the dashboard with 3D representations of each machine and OEE trends over time.
