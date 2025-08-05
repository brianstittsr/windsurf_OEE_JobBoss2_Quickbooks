from flask import Flask, render_template, jsonify, request
import json
import logging
import math
import os
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='static', static_url_path='/static')

# Enable hot reload and other development features
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0  # Disable caching for development

# Store some mock data for JobBoss2 and QuickBooks integration
mock_data = {
    'jobboss': {
        'active_jobs': 12,
        'pending_jobs': 5,
        'completed_jobs': 87,
        'total_revenue': 342500.00,
        'top_customers': ['Aerospace Inc.', 'Medical Devices Co.', 'Defense Systems Ltd'],
        'jobs': [
            {
                'job_id': 'JB-1234',
                'customer': 'Aerospace Inc.',
                'part': 'Wing Component A-7',
                'quantity': 50,
                'due_date': '2025-08-15',
                'status': 'In Progress',
                'machine': 'Okuma MU-5000V',
                'completion': 65,
                'estimated_revenue': 28500.00
            },
            {
                'job_id': 'JB-1235',
                'customer': 'Medical Devices Co.',
                'part': 'Surgical Instrument X-22',
                'quantity': 200,
                'due_date': '2025-08-10',
                'status': 'In Progress',
                'machine': 'Doosan DVF 5000',
                'completion': 80,
                'estimated_revenue': 42000.00
            },
            {
                'job_id': 'JB-1236',
                'customer': 'Defense Systems Ltd',
                'part': 'Connector Assembly B-15',
                'quantity': 100,
                'due_date': '2025-08-20',
                'status': 'In Progress',
                'machine': 'Okuma Genos L300',
                'completion': 45,
                'estimated_revenue': 35000.00
            },
            {
                'job_id': 'JB-1237',
                'customer': 'Automotive Solutions',
                'part': 'Transmission Component T-9',
                'quantity': 300,
                'due_date': '2025-08-25',
                'status': 'In Progress',
                'machine': 'Doosan Puma 4100',
                'completion': 30,
                'estimated_revenue': 27500.00
            }
        ],
        'materials': [
            {'name': 'Aluminum 6061', 'in_stock': 1250, 'units': 'kg', 'reorder_point': 500},
            {'name': 'Stainless Steel 316', 'in_stock': 850, 'units': 'kg', 'reorder_point': 400},
            {'name': 'Titanium Grade 5', 'in_stock': 320, 'units': 'kg', 'reorder_point': 200},
            {'name': 'Carbon Fiber Sheet', 'in_stock': 45, 'units': 'sheets', 'reorder_point': 20}
        ]
    },
    'quickbooks': {
        'invoices_due': 8,
        'invoices_paid': 24,
        'total_receivables': 128750.00,
        'total_payables': 45320.00,
        'cash_flow': 83430.00,
        'recent_invoices': [
            {'invoice_id': 'INV-2025-089', 'customer': 'Aerospace Inc.', 'amount': 32450.00, 'due_date': '2025-08-15', 'status': 'Unpaid'},
            {'invoice_id': 'INV-2025-088', 'customer': 'Medical Devices Co.', 'amount': 28750.00, 'due_date': '2025-08-10', 'status': 'Unpaid'},
            {'invoice_id': 'INV-2025-087', 'customer': 'Defense Systems Ltd', 'amount': 45320.00, 'due_date': '2025-08-05', 'status': 'Paid'},
            {'invoice_id': 'INV-2025-086', 'customer': 'Automotive Solutions', 'amount': 22230.00, 'due_date': '2025-08-01', 'status': 'Paid'}
        ],
        'monthly_revenue': [
            {'month': 'Jan', 'amount': 245000.00},
            {'month': 'Feb', 'amount': 232000.00},
            {'month': 'Mar', 'amount': 258000.00},
            {'month': 'Apr', 'amount': 271000.00},
            {'month': 'May', 'amount': 285000.00},
            {'month': 'Jun', 'amount': 302000.00},
            {'month': 'Jul', 'amount': 328000.00},
            {'month': 'Aug', 'amount': 342500.00}
        ]
    },
    'oee_history': {
        'Okuma MU-5000V': [
            {'date': '2025-08-01', 'oee': 82.5},
            {'date': '2025-08-02', 'oee': 84.2},
            {'date': '2025-08-03', 'oee': 81.7},
            {'date': '2025-08-04', 'oee': 85.3},
            {'date': '2025-08-05', 'oee': 83.8}
        ],
        'Okuma Genos L300': [
            {'date': '2025-08-01', 'oee': 78.3},
            {'date': '2025-08-02', 'oee': 80.1},
            {'date': '2025-08-03', 'oee': 79.5},
            {'date': '2025-08-04', 'oee': 81.2},
            {'date': '2025-08-05', 'oee': 80.7}
        ],
        'Doosan DVF 5000': [
            {'date': '2025-08-01', 'oee': 88.2},
            {'date': '2025-08-02', 'oee': 87.5},
            {'date': '2025-08-03', 'oee': 89.1},
            {'date': '2025-08-04', 'oee': 86.8},
            {'date': '2025-08-05', 'oee': 88.5}
        ],
        'Doosan Puma 4100': [
            {'date': '2025-08-01', 'oee': 75.8},
            {'date': '2025-08-02', 'oee': 77.2},
            {'date': '2025-08-03', 'oee': 76.5},
            {'date': '2025-08-04', 'oee': 78.3},
            {'date': '2025-08-05', 'oee': 77.9}
        ]
    }
}

@app.route('/')
def index():
    logger.info('Command Center dashboard requested')
    return render_template('command_center.html')

@app.route('/classic')
def classic_dashboard():
    logger.info('Classic dashboard requested')
    return render_template('dashboard.html')

@app.route('/api/dashboard-data')
def dashboard_data():
    """API endpoint to provide additional dashboard data"""
    # In a real implementation, this would fetch data from JobBoss2 and QuickBooks APIs
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'jobboss': mock_data['jobboss'],
        'quickbooks': mock_data['quickbooks'],
        'oee_history': mock_data['oee_history']
    })

@app.route('/api/jobs')
def jobs_data():
    """API endpoint to provide JobBoss2 jobs data"""
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'jobs': mock_data['jobboss']['jobs']
    })

@app.route('/api/materials')
def materials_data():
    """API endpoint to provide materials inventory data"""
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'materials': mock_data['jobboss']['materials']
    })

@app.route('/api/invoices')
def invoices_data():
    """API endpoint to provide QuickBooks invoices data"""
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'invoices': mock_data['quickbooks']['recent_invoices']
    })

@app.route('/api/revenue')
def revenue_data():
    """API endpoint to provide QuickBooks revenue data"""
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'revenue': mock_data['quickbooks']['monthly_revenue']
    })

@app.route('/api/oee-history')
def oee_history_data():
    """API endpoint to provide historical OEE data"""
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'oee_history': mock_data['oee_history']
    })

@app.route('/api/dashboard-summary')
def dashboard_summary():
    """API endpoint to provide summary metrics for dashboard cards"""
    import random
    import time
    
    # Generate realistic, time-based variations
    current_time = time.time()
    
    # Base values with realistic fluctuations
    base_revenue = 2847500
    revenue_variation = math.sin(current_time / 3600) * 50000 + random.uniform(-25000, 25000)
    total_revenue = base_revenue + revenue_variation
    
    # Active jobs with slight variations
    base_jobs = 23
    jobs_variation = random.choice([-1, 0, 0, 1]) if random.random() < 0.3 else 0
    active_jobs = max(15, min(30, base_jobs + jobs_variation))
    
    # Alerts based on materials and jobs
    alerts = sum(1 for material in mock_data['jobboss']['materials'] 
                if material['in_stock'] <= material['reorder_point'])
    
    today = datetime.now().strftime('%Y-%m-%d')
    overdue_jobs = sum(1 for job in mock_data['jobboss']['jobs'] 
                      if job['due_date'] < today and job['completion'] < 100)
    alerts += overdue_jobs
    
    # Add random maintenance alerts
    if random.random() < 0.1:  # 10% chance of maintenance alert
        alerts += random.randint(1, 2)
    
    # Performance metrics with realistic variations
    on_time_delivery = 92.3 + random.uniform(-2, 2)
    avg_lead_time = 12.5 + random.uniform(-1, 1)
    
    return json.dumps({
        'timestamp': datetime.now().isoformat(),
        'total_revenue': round(total_revenue, 2),
        'active_jobs': active_jobs,
        'alerts': max(0, alerts),
        'on_time_delivery': round(on_time_delivery, 1),
        'avg_lead_time': round(avg_lead_time, 1)
    })

@app.route('/health')
def health():
    return {'status': 'ok'}

# Routes for detailed pages
@app.route('/analytics')
def analytics_page():
    logger.info('Analytics page requested')
    return render_template('placeholder.html', title='Analytics Dashboard', 
                           message='Detailed analytics will be available here.')

@app.route('/jobboss')
def jobboss_page():
    logger.info('JobBOSS² page requested')
    return render_template('jobboss.html')

@app.route('/quickbooks')
def quickbooks_page():
    logger.info('QuickBooks page requested')
    return render_template('placeholder.html', title='QuickBooks Integration', 
                           message='QuickBooks detailed financial data will be available here.')

@app.route('/oee')
def oee_page():
    logger.info('OEE page requested')
    return render_template('placeholder.html', title='OEE Data Analysis', 
                           message='Detailed OEE metrics and analysis will be available here.')

@app.route('/mills')
def mills_page():
    logger.info('Mills page requested')
    return render_template('placeholder.html', title='Mills Dashboard', 
                           message='Detailed information about mill machines will be available here.')

@app.route('/lathes')
def lathes_page():
    logger.info('Lathes page requested')
    return render_template('placeholder.html', title='Lathes Dashboard', 
                           message='Detailed information about lathe machines will be available here.')

@app.route('/machinists')
def machinists_page():
    logger.info('Machinists page requested')
    return render_template('machinists.html')

@app.route('/schedules')
def schedules_page():
    logger.info('Schedules page requested')
    return render_template('schedules.html')

@app.route('/machines')
def machines_page():
    logger.info('Machines page requested')
    return render_template('machines.html')

# Create necessary directories if they don't exist
os.makedirs('templates', exist_ok=True)
os.makedirs('static/omniverse_extension/thumbnails', exist_ok=True)

# For Vercel deployment
if __name__ == '__main__':
    logger.info('Starting Flask app')
    # Run the Flask app for local development
    app.run(debug=True, host='0.0.0.0', port=5000)
else:
    # For Vercel serverless deployment
    logger.info('Flask app initialized for serverless deployment')
