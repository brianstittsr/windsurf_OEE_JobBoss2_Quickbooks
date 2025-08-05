from flask import Flask, request, jsonify
import json
import logging
import os
import sys
from datetime import datetime

# Add parent directory to path to import from main app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.route('/api/websocket', methods=['POST'])
def websocket_handler():
    """
    Serverless replacement for WebSocket functionality
    Accepts POST requests with machine data and returns processed response
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        logger.info(f"Received data: {json.dumps(data, indent=2)}")
        
        # Process machine data if present
        if "machines" in data:
            logger.info(f"Processing data for {len(data['machines'])} machines:")
            for machine in data["machines"]:
                logger.info(f"  - {machine['name']}: OEE={machine['oee']}%, Job={machine['job']}, Revenue=${machine['revenue']}")
        
        # Return processed data
        response = {
            'status': 'success',
            'message': 'Data received and processed',
            'echo': data,
            'timestamp': str(datetime.now())
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error processing request: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/websocket', methods=['GET'])
def websocket_status():
    """Health check for the websocket API"""
    return jsonify({
        'status': 'ok',
        'message': 'WebSocket API endpoint is running',
        'endpoint': '/api/websocket'
    })

if __name__ == '__main__':
    app.run(debug=True)
