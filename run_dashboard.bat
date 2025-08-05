@echo off
REM Start script to run WebSocket server and OEE simulator

echo Starting OEE Dashboard with Flask...

REM Start the WebSocket server
start "WebSocket Server" cmd /c "python simple_server.py"

REM Wait for WebSocket server to initialize
timeout /t 2 /nobreak

REM Start the OEE data simulator
start "OEE Simulator" cmd /c "python n8n_middleware\simulate_oee_data.py"

REM Wait for OEE simulator to initialize
timeout /t 2 /nobreak

REM Start the Flask web application with hot reload
start "Flask Dashboard" cmd /c "python app.py"

REM Wait for Flask to start
timeout /t 3 /nobreak

REM Open the dashboard in the default browser
start http://localhost:5000

echo Dashboard is running with hot reload enabled.
echo.
echo Flask server running at: http://localhost:5000
echo WebSocket server running at: ws://localhost:8766
echo.
echo Press Ctrl+C in each window to stop the servers.

REM Keep the batch file running until user presses Ctrl+C
pause > nul

echo Stopping all Python processes...
taskkill /F /IM python.exe
