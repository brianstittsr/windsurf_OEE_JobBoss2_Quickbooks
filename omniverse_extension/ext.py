import omni.ext
import omni.ui as ui
import omni.usd
import os
import random
import asyncio
import websockets
import threading
import json
import logging
from collections import deque
import subprocess
from datetime import datetime

LOG_FILE = 'omniverse_extension/dashboard.log'
REFRESH_LOG_FILE = 'omniverse_extension/refresh_history.log'
logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format='%(asctime)s %(levelname)s: %(message)s')

MACHINES = [
    {
        "name": "Okuma MU-5000V",
        "type": "5-Axis Mill",
        "thumbnail": "thumbnails/okuma_mu5000v.png"
    },
    {
        "name": "Okuma Genos L300",
        "type": "4-Axis Lathe",
        "thumbnail": "thumbnails/okuma_genos_l300.png"
    },
    {
        "name": "Doosan DVF 5000",
        "type": "5-Axis Mill",
        "thumbnail": "thumbnails/doosan_dvf_5000.png"
    },
    {
        "name": "Doosan Puma 4100",
        "type": "4-Axis Lathe",
        "thumbnail": "thumbnails/doosan_puma_4100.png"
    }
]

def get_oee_color(oee):
    if oee >= 85:
        return (0.0, 1.0, 0.0, 1.0)
    elif 70 <= oee < 85:
        return (1.0, 1.0, 0.0, 1.0)
    else:
        return (1.0, 0.0, 0.0, 1.0)

def mock_machine_data():
    data = []
    for machine in MACHINES:
        data.append({
            "name": machine["name"],
            "type": machine["type"],
            "oee": round(random.uniform(65, 95), 1),
            "job": f"JB-{random.randint(1000, 9999)}",
            "revenue": round(random.uniform(5000, 50000), 2),
            "thumbnail": machine["thumbnail"]
        })
    return data

def log_refresh_event(event_message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(REFRESH_LOG_FILE, 'a') as f:
        f.write(f"[{timestamp}] {event_message}\n")

class DashboardExtension(omni.ext.IExt):
    def on_startup(self, ext_id):
        logging.info("DashboardExtension started with refresh history logging.")
        self._window = ui.Window("Smart Shop Dashboard", width=1400, height=800)
        self._stage = omni.usd.get_context().get_stage()
        self._machine_data = mock_machine_data()
        self._oee_history = deque(maxlen=20)
        self._refresh_status_label = None
        self._refresh_history_area = None
        self._build_ui()
        self._start_websocket_listener()

    def _build_ui(self):
        with self._window.frame:
            with ui.TabBar():
                with ui.Tab("Dashboard View"):
                    self._build_dashboard_view()
                with ui.Tab("Analytics View"):
                    self._build_analytics_view()
                with ui.Tab("Logs View"):
                    self._build_logs_view()
        logging.info("UI built with refresh history.")

    def _build_dashboard_view(self):
        with ui.VStack():
            ui.Label("ECI JobBOSS² + QuickBooks + OEE Dashboard", height=30)
            ui.Spacer(height=10)
            with ui.HStack():
                ui.Button("Manual Refresh (QuickBooks + JobBoss2)", clicked_fn=self._manual_refresh)
                self._refresh_status_label = ui.Label("", height=20)
            ui.Spacer(height=10)
            for machine in self._machine_data:
                with ui.HStack(height=100):
                    if os.path.exists(machine["thumbnail"]):
                        ui.Image(machine["thumbnail"], width=120, height=80)
                    else:
                        ui.Label("[No Image]", width=120)
                    with ui.VStack():
                        ui.Label(f"{machine['name']} ({machine['type']})", height=20)
                        ui.Label(f"OEE: {machine['oee']}%", height=20)
                        ui.Label(f"Active Job: {machine['job']}", height=20)
                        ui.Label(f"Revenue: ${machine['revenue']}", height=20)

    def _manual_refresh(self):
        if self._refresh_status_label:
            self._refresh_status_label.text = "Refreshing..."
        logging.info("Manual refresh triggered.")
        log_refresh_event("Manual refresh started.")
        try:
            subprocess.Popen(["python3", "n8n_middleware/push_to_dashboard.py", json.dumps({"trigger": "manual"})])
        except Exception as e:
            logging.error(f"Failed to trigger manual refresh: {e}")
        finally:
            asyncio.get_event_loop().call_later(5, self._update_refresh_status)

    def _update_refresh_status(self):
        if self._refresh_status_label:
            self._refresh_status_label.text = "Last refresh complete."
            logging.info("Manual refresh completed.")
            log_refresh_event("Manual refresh completed.")
            self._update_refresh_history()

    def _build_analytics_view(self):
        with ui.VStack():
            ui.Label("OEE & Financial Analytics", height=30)
            ui.Spacer(height=10)
            ui.Label("Click Manual Refresh to update data immediately.", height=20)

    def _build_logs_view(self):
        ui.Label("Live Log Viewer", height=30)
        self._log_area = ui.StringField(multiline=True, height=300, readonly=True)
        self._refresh_history_area = ui.StringField(multiline=True, height=300, readonly=True)
        self._update_log_viewer()
        self._update_refresh_history()

    def _update_log_viewer(self):
        try:
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, "r") as log_file:
                    lines = log_file.readlines()[-30:]
                    self._log_area.model.set_value("".join(lines))
        except Exception as e:
            logging.error(f"Failed to update log viewer: {e}")

    def _update_refresh_history(self):
        try:
            if os.path.exists(REFRESH_LOG_FILE):
                with open(REFRESH_LOG_FILE, "r") as f:
                    lines = f.readlines()[-20:]
                    self._refresh_history_area.model.set_value("".join(lines))
        except Exception as e:
            logging.error(f"Failed to update refresh history: {e}")

    def _update_oee_rings(self):
        for machine in self._machine_data:
            prim_path = f"/FactoryFloor/Machines/{machine['name'].replace(' ', '_')}/OEE_Ring"
            prim = self._stage.GetPrimAtPath(prim_path)
            if prim.IsValid():
                color = get_oee_color(machine["oee"])
                prim.GetAttribute("primvars:displayColor").Set([color])
                logging.info(f"Updated OEE ring color for {machine['name']} to {color}.")
        self._update_log_viewer()

    def _start_websocket_listener(self):
        def run_ws():
            asyncio.run(self._ws_handler())
        thread = threading.Thread(target=run_ws, daemon=True)
        thread.start()
        logging.info("WebSocket listener started on ws://localhost:8765")

    async def _ws_handler(self):
        ws_url = "ws://localhost:8765"
        try:
            async with websockets.connect(ws_url) as websocket:
                while True:
                    msg = await websocket.recv()
                    data = json.loads(msg)
                    self._update_data(data)
        except Exception as e:
            logging.error(f"WebSocket connection error: {e}")

    def _update_data(self, data):
        self._machine_data = data.get("machines", mock_machine_data())
        avg_oee = sum([m["oee"] for m in self._machine_data]) / len(self._machine_data)
        self._oee_history.append(avg_oee)
        self._window.frame.clear()
        self._build_ui()
        self._update_oee_rings()
        logging.info("Machine data updated from WebSocket.")
