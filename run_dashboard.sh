#!/bin/bash
# Start script to run OEE simulator and Omniverse Kit extension

echo "Starting OEE data simulator..."
python3 n8n_middleware/simulate_oee_data.py &
SIM_PID=$!

echo "Launching Omniverse Kit with JobBOSS² Dashboard extension..."
# Adjust the path to your Omniverse Kit executable as needed
/opt/nvidia/omniverse/kit/kit.sh --ext-folder omniverse_extension --enable omniverse_jobboss_dashboard

# Stop simulator when Kit closes
kill $SIM_PID
