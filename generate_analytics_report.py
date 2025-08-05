
import json
import os
import matplotlib.pyplot as plt
from fpdf import FPDF

LOG_FILE = 'omniverse_extension/dashboard.log'
REPORT_FILE = 'omniverse_extension/analytics_report.pdf'

def generate_charts(data):
    # OEE chart
    oee_values = [m['oee'] for m in data['machines']]
    plt.figure(figsize=(6, 4))
    plt.plot(oee_values, marker='o')
    plt.title('OEE Trend')
    plt.xlabel('Machine Index')
    plt.ylabel('OEE %')
    plt.grid(True)
    plt.tight_layout()
    plt.savefig('omniverse_extension/oee_chart.png')
    plt.close()

    # Revenue chart
    machine_names = [m['name'] for m in data['machines']]
    revenue_values = [m['revenue'] for m in data['machines']]
    plt.figure(figsize=(6, 4))
    plt.bar(machine_names, revenue_values, color='skyblue')
    plt.title('Revenue by Machine')
    plt.ylabel('Revenue ($)')
    plt.xticks(rotation=30)
    plt.tight_layout()
    plt.savefig('omniverse_extension/revenue_chart.png')
    plt.close()

def generate_pdf(data):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, "Analytics Report", 0, 1, 'C')

    pdf.set_font("Arial", '', 12)
    pdf.multi_cell(0, 10, "This report contains current OEE trends, revenue data, and forecasts for all machines.")

    # Insert charts
    if os.path.exists('omniverse_extension/oee_chart.png'):
        pdf.image('omniverse_extension/oee_chart.png', x=10, y=50, w=180)
    if os.path.exists('omniverse_extension/revenue_chart.png'):
        pdf.add_page()
        pdf.image('omniverse_extension/revenue_chart.png', x=10, y=20, w=180)

    pdf.output(REPORT_FILE)
    print(f"Analytics report saved to {REPORT_FILE}")

if __name__ == "__main__":
    # Example mock data
    data = {
        "machines": [
            {"name": "Okuma MU-5000V", "oee": 88.5, "revenue": 23000},
            {"name": "Okuma Genos L300", "oee": 74.2, "revenue": 18000},
            {"name": "Doosan DVF 5000", "oee": 65.7, "revenue": 22000},
            {"name": "Doosan Puma 4100", "oee": 90.3, "revenue": 26000}
        ]
    }
    generate_charts(data)
    generate_pdf(data)
