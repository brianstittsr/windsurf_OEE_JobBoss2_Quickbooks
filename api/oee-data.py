from flask import Flask, jsonify
import random
import time
import math
from datetime import datetime

app = Flask(__name__)

@app.route('/api/oee-data', methods=['GET'])
def generate_oee_data():
    """
    Serverless OEE data generator
    Returns simulated real-time OEE data for machines
    """
    
    # Machine configurations
    machines = [
        {"name": "Okuma MU-5000V", "base_oee": 85, "job": "Wing Component A-7", "base_revenue": 28500},
        {"name": "Doosan DVF 5000", "base_oee": 82, "job": "Surgical Instrument X-22", "base_revenue": 42000},
        {"name": "Okuma Genos L300", "base_oee": 78, "job": "Connector Assembly B-15", "base_revenue": 35000},
        {"name": "Doosan Puma 4100", "base_oee": 80, "job": "Transmission Component T-9", "base_revenue": 27500},
        {"name": "Mazak VTC-300C", "base_oee": 83, "job": "Bracket Assembly C-12", "base_revenue": 31200},
        {"name": "Haas VF-4SS", "base_oee": 79, "job": "Housing Component D-8", "base_revenue": 29800}
    ]
    
    current_time = time.time()
    generated_data = []
    
    for machine in machines:
        # Generate realistic OEE variations
        time_factor = math.sin(current_time / 300 + hash(machine["name"]) % 100) * 5
        random_factor = random.uniform(-3, 3)
        oee = max(60, min(95, machine["base_oee"] + time_factor + random_factor))
        
        # Calculate revenue based on OEE performance
        revenue_multiplier = oee / 100
        current_revenue = machine["base_revenue"] * revenue_multiplier * random.uniform(0.8, 1.2)
        
        # Generate status based on OEE
        if oee >= 85:
            status = "Optimal"
        elif oee >= 75:
            status = "Good"
        elif oee >= 65:
            status = "Warning"
        else:
            status = "Critical"
        
        machine_data = {
            "name": machine["name"],
            "oee": round(oee, 1),
            "job": machine["job"],
            "revenue": round(current_revenue, 2),
            "status": status,
            "timestamp": datetime.now().isoformat(),
            "availability": round(random.uniform(85, 98), 1),
            "performance": round(random.uniform(80, 95), 1),
            "quality": round(random.uniform(92, 99), 1)
        }
        
        generated_data.append(machine_data)
    
    return jsonify({
        "machines": generated_data,
        "timestamp": datetime.now().isoformat(),
        "total_machines": len(generated_data)
    })

@app.route('/api/oee-data/health', methods=['GET'])
def health_check():
    """Health check for OEE data API"""
    return jsonify({
        'status': 'ok',
        'message': 'OEE Data API is running',
        'endpoint': '/api/oee-data'
    })

if __name__ == '__main__':
    app.run(debug=True)
