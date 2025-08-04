#!/usr/bin/env python3
"""
Mobile Pro - Demo Web Interface
A simple Flask server to showcase the cellphone retail store system
"""

from flask import Flask, render_template_string, jsonify
import json
import os
from pathlib import Path

app = Flask(__name__)

def load_doctype_data():
    """Load all doctype definitions"""
    doctypes = {}
    base_path = Path("/workspace/mobile_pro/mobile_pro/doctype")
    
    if base_path.exists():
        for doctype_dir in base_path.iterdir():
            if doctype_dir.is_dir():
                json_file = doctype_dir / f"{doctype_dir.name}.json"
                if json_file.exists():
                    try:
                        with open(json_file, 'r') as f:
                            data = json.load(f)
                            doctypes[doctype_dir.name] = data
                    except json.JSONDecodeError:
                        continue
    return doctypes

def get_doctype_summary(doctype_data):
    """Get summary info about a doctype"""
    return {
        'name': doctype_data.get('name', 'Unknown'),
        'module': doctype_data.get('module', 'Unknown'),
        'istable': doctype_data.get('istable', 0),
        'field_count': len(doctype_data.get('fields', [])),
        'description': doctype_data.get('description', 'No description available')
    }

# HTML Templates
HOME_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Mobile Pro - Cellphone Retail Store System</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; margin-bottom: 40px; }
        .header h1 { color: #2c3e50; margin-bottom: 10px; }
        .header p { color: #7f8c8d; font-size: 18px; }
        .modules { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin-bottom: 40px; }
        .module { background: #ecf0f1; padding: 20px; border-radius: 8px; border-left: 4px solid #3498db; }
        .module h3 { color: #2c3e50; margin-top: 0; }
        .module .status { padding: 5px 10px; border-radius: 15px; font-size: 12px; font-weight: bold; display: inline-block; margin-bottom: 10px; }
        .status.completed { background: #2ecc71; color: white; }
        .status.in-progress { background: #f39c12; color: white; }
        .status.pending { background: #95a5a6; color: white; }
        .doctypes { margin-top: 30px; }
        .doctype-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 15px; }
        .doctype-card { background: white; border: 1px solid #bdc3c7; border-radius: 5px; padding: 15px; }
        .doctype-card h4 { margin: 0 0 10px 0; color: #34495e; }
        .doctype-card .meta { font-size: 12px; color: #7f8c8d; }
        .features { background: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0; }
        .features h3 { color: #27ae60; margin-top: 0; }
        .feature-list { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 10px; }
        .nav { background: #34495e; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
        .nav a { color: white; text-decoration: none; margin-right: 20px; padding: 5px 10px; border-radius: 3px; }
        .nav a:hover { background: #2c3e50; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📱 Mobile Pro</h1>
            <p>Comprehensive Cellphone Retail Store Management System</p>
        </div>

        <div class="nav">
            <a href="/">🏠 Home</a>
            <a href="/doctypes">📋 Data Models</a>
            <a href="/api/stats">📊 Statistics</a>
        </div>

        <div class="features">
            <h3>🚀 System Features</h3>
            <div class="feature-list">
                <div>✅ Advanced POS System</div>
                <div>✅ Device Repair Management</div>
                <div>✅ Equipment Rental System</div>
                <div>✅ Subscription Management</div>
                <div>✅ Customer Support Tickets</div>
                <div>🚧 Internal Task Management</div>
                <div>🚧 Sales Agent Portal</div>
                <div>🚧 Customer Portal</div>
                <div>🚧 Business Intelligence</div>
            </div>
        </div>

        <div class="modules">
            <div class="module">
                <span class="status completed">COMPLETED</span>
                <h3>🛒 Point of Sale (POS)</h3>
                <p>Advanced POS with inventory tracking, serial number management, and commission tracking.</p>
                <ul>
                    <li>Real-time inventory updates</li>
                    <li>Serial number tracking</li>
                    <li>Multiple payment methods</li>
                    <li>Commission calculations</li>
                </ul>
            </div>

            <div class="module">
                <span class="status completed">COMPLETED</span>
                <h3>🔧 Device Repair</h3>
                <p>Complete repair lifecycle management with technician assignment and warranty tracking.</p>
                <ul>
                    <li>Repair status tracking</li>
                    <li>Cost estimation & billing</li>
                    <li>Technician workload management</li>
                    <li>Customer notifications</li>
                </ul>
            </div>

            <div class="module">
                <span class="status completed">COMPLETED</span>
                <h3>📱 Device Rental</h3>
                <p>Comprehensive rental management with contracts, deposits, and condition tracking.</p>
                <ul>
                    <li>Rental agreements & contracts</li>
                    <li>Security deposit management</li>
                    <li>Late fee calculations</li>
                    <li>Device condition monitoring</li>
                </ul>
            </div>

            <div class="module">
                <span class="status completed">COMPLETED</span>
                <h3>📋 Subscription Management</h3>
                <p>Recurring service plans with usage tracking and automatic billing.</p>
                <ul>
                    <li>Data/Voice/SMS plans</li>
                    <li>Usage limit monitoring</li>
                    <li>Auto-renewal processing</li>
                    <li>Plan upgrades/downgrades</li>
                </ul>
            </div>

            <div class="module">
                <span class="status in-progress">IN PROGRESS</span>
                <h3>🎧 Customer Support</h3>
                <p>Ticketing system with priority handling, escalation, and SLA tracking.</p>
                <ul>
                    <li>Multi-level escalation</li>
                    <li>Response time tracking</li>
                    <li>Customer satisfaction rating</li>
                    <li>Knowledge base integration</li>
                </ul>
            </div>

            <div class="module">
                <span class="status pending">PENDING</span>
                <h3>📊 Business Intelligence</h3>
                <p>Real-time dashboards and comprehensive reporting for business insights.</p>
                <ul>
                    <li>Sales analytics</li>
                    <li>Revenue tracking</li>
                    <li>Performance metrics</li>
                    <li>Custom reports</li>
                </ul>
            </div>
        </div>

        <div class="doctypes">
            <h3>📋 Data Models ({{ doctype_count }} doctypes)</h3>
            <div class="doctype-grid">
                {% for name, doctype in doctypes.items() %}
                <div class="doctype-card">
                    <h4>{{ doctype.name }}</h4>
                    <div class="meta">
                        Fields: {{ doctype.field_count }} | 
                        {% if doctype.istable %}Child Table{% else %}Master{% endif %}
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>

        <div style="margin-top: 40px; padding: 20px; background: #ecf0f1; border-radius: 5px; text-align: center;">
            <p><strong>Mobile Pro</strong> - Built with ❤️ using Frappe Framework</p>
            <p style="font-size: 12px; color: #7f8c8d;">A comprehensive solution for cellphone retail store management</p>
        </div>
    </div>
</body>
</html>
"""

DOCTYPES_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Mobile Pro - Data Models</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .nav { background: #34495e; padding: 15px; border-radius: 5px; margin-bottom: 20px; }
        .nav a { color: white; text-decoration: none; margin-right: 20px; padding: 5px 10px; border-radius: 3px; }
        .nav a:hover { background: #2c3e50; }
        .doctype { margin: 20px 0; padding: 20px; border: 1px solid #bdc3c7; border-radius: 8px; }
        .doctype h3 { color: #2c3e50; margin-top: 0; }
        .field-table { width: 100%; border-collapse: collapse; margin: 10px 0; }
        .field-table th, .field-table td { padding: 8px; text-align: left; border-bottom: 1px solid #ecf0f1; }
        .field-table th { background: #f8f9fa; font-weight: bold; }
        .required { color: #e74c3c; font-weight: bold; }
        .readonly { color: #95a5a6; }
    </style>
</head>
<body>
    <div class="container">
        <div class="nav">
            <a href="/">🏠 Home</a>
            <a href="/doctypes">📋 Data Models</a>
            <a href="/api/stats">📊 Statistics</a>
        </div>
        
        <h1>📋 Data Models</h1>
        
        {% for name, doctype in doctypes.items() %}
        <div class="doctype">
            <h3>{{ doctype.name }}</h3>
            <p><strong>Module:</strong> {{ doctype.module }} | 
               <strong>Type:</strong> {% if doctype.istable %}Child Table{% else %}Master Document{% endif %} |
               <strong>Fields:</strong> {{ doctype.fields|length }}</p>
            
            <table class="field-table">
                <thead>
                    <tr>
                        <th>Field Name</th>
                        <th>Type</th>
                        <th>Label</th>
                        <th>Properties</th>
                    </tr>
                </thead>
                <tbody>
                    {% for field in doctype.fields %}
                    <tr>
                        <td><code>{{ field.fieldname }}</code></td>
                        <td>{{ field.fieldtype }}</td>
                        <td>{{ field.label or '-' }}</td>
                        <td>
                            {% if field.reqd %}🔴 Required{% endif %}
                            {% if field.read_only %}📖 Read Only{% endif %}
                            {% if field.unique %}⭐ Unique{% endif %}
                            {% if field.in_list_view %}📋 List View{% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    doctypes = load_doctype_data()
    doctype_summaries = {name: get_doctype_summary(data) for name, data in doctypes.items()}
    return render_template_string(HOME_TEMPLATE, 
                                doctypes=doctype_summaries, 
                                doctype_count=len(doctypes))

@app.route('/doctypes')
def doctypes():
    doctypes = load_doctype_data()
    return render_template_string(DOCTYPES_TEMPLATE, doctypes=doctypes)

@app.route('/api/stats')
def api_stats():
    doctypes = load_doctype_data()
    stats = {
        'total_doctypes': len(doctypes),
        'master_doctypes': len([d for d in doctypes.values() if not d.get('istable')]),
        'child_doctypes': len([d for d in doctypes.values() if d.get('istable')]),
        'total_fields': sum(len(d.get('fields', [])) for d in doctypes.values()),
        'modules': list(set(d.get('module', 'Unknown') for d in doctypes.values())),
        'doctype_names': list(doctypes.keys())
    }
    return jsonify(stats)

if __name__ == '__main__':
    print("🚀 Starting Mobile Pro Demo Server...")
    print("📋 Loading doctypes...")
    doctypes = load_doctype_data()
    print(f"✅ Loaded {len(doctypes)} doctypes")
    print("🌐 Server will be available at http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)