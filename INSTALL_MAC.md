# 📱 Mobile Pro - macOS Installation Guide

## 🚀 Quick Installation

### Step 1: Download the System
Download and extract the Mobile Pro package:

```bash
# Download the package (or copy from the workspace)
# Extract it
tar -xzf mobile-pro-complete.tar.gz
cd mobile-pro-complete
```

### Step 2: Run the Setup
```bash
# Make setup script executable
chmod +x setup_local.py

# Run the automated setup
python3 setup_local.py
```

### Step 3: Start the System
```bash
# Run Mobile Pro
./run_mobile_pro.sh
```

### Step 4: Access the System
Open your browser and go to:
- **Main Interface**: http://localhost:5000
- **Data Models**: http://localhost:5000/doctypes  
- **API Statistics**: http://localhost:5000/api/stats

## 🛠 Manual Installation (Alternative)

If the automated setup doesn't work:

### Prerequisites
1. **Python 3.8+** - Install from https://python.org
2. **pip** - Usually comes with Python

### Manual Steps
```bash
# 1. Create virtual environment
python3 -m venv mobile_pro_env

# 2. Activate virtual environment
source mobile_pro_env/bin/activate

# 3. Install Flask
pip install flask

# 4. Run the server
python3 demo_server.py
```

## 📋 What You'll See

### 🏠 Home Page (localhost:5000)
- **System Overview** with 6 major modules
- **Feature Status** (completed/in-progress/pending)
- **Module Cards** showing capabilities
- **DocType Summary** with data model count

### 📊 Data Models Page (/doctypes)
- **Complete Database Schema** for all modules
- **Field Specifications** with types and properties
- **Table Relationships** and data structure

### 📈 API Endpoint (/api/stats)
- **System Statistics** in JSON format
- **DocType Counts** and field metrics
- **Module Information** for developers

## 🔧 System Features

### ✅ **Completed Modules**

#### 🛒 **POS System**
- Real-time inventory tracking
- Serial number management  
- Commission calculations
- Multiple payment methods
- Walk-in customer handling

#### 🔧 **Device Repair**
- Complete repair lifecycle
- Technician assignment & workload
- Cost estimation & billing
- Customer notifications
- Warranty management

#### 📱 **Device Rental**
- Rental contracts & agreements
- Security deposit management
- Late fee calculations
- Device condition monitoring
- Overdue tracking

#### 📋 **Subscription Management**
- Service plan management (Data/Voice/SMS)
- Usage limit monitoring
- Auto-renewal processing
- Plan upgrades/downgrades
- Billing integration

#### 🎧 **Customer Support** (In Progress)
- Multi-level escalation
- Response time tracking
- Customer satisfaction rating
- Communication logging

### 🚧 **In Development**
- Internal Task Management
- Sales Agent Portal
- Customer Portal  
- Business Intelligence Dashboards

## 📊 Technical Architecture

### **DocTypes Created**
1. **Mobile Pro POS** - Point of sale transactions
2. **Mobile Pro POS Item** - Transaction line items
3. **Device Repair** - Repair order management
4. **Device Rental** - Equipment rental tracking
5. **Rental Item** - Rental line items
6. **Subscription Plan** - Service plan definitions
7. **Customer Subscription** - Customer subscriptions
8. **Customer Support Ticket** - Support case management

### **Business Logic Features**
- **Automatic ID Generation** for all documents
- **Status Workflow Management** with validation
- **Commission Tracking** for sales staff
- **Serial Number Lifecycle** management
- **Usage Monitoring** for subscriptions
- **SLA Tracking** for support tickets
- **Automated Billing** for rentals/subscriptions

## 🔍 Troubleshooting

### Common Issues

1. **Python not found**
   ```bash
   # Install Python 3.8+ from python.org
   # Or use Homebrew:
   brew install python3
   ```

2. **Permission denied on scripts**
   ```bash
   chmod +x setup_local.py
   chmod +x run_mobile_pro.sh
   ```

3. **Flask not found**
   ```bash
   # Make sure virtual environment is activated
   source mobile_pro_env/bin/activate
   pip install flask
   ```

4. **Port 5000 in use**
   ```bash
   # Edit demo_server.py and change port
   # Look for: app.run(host='0.0.0.0', port=5000, debug=True)
   # Change to: app.run(host='0.0.0.0', port=5001, debug=True)
   ```

## 📞 Development Notes

This is a **demonstration system** showcasing:
- Complete Frappe framework structure
- Business logic for cellphone retail operations
- API endpoints for system integration
- Role-based permission structure
- Comprehensive data models

The system demonstrates enterprise-level functionality while remaining easy to explore and understand.

## 🎯 Next Steps

After exploring the current system:
1. **Review the data models** at `/doctypes`
2. **Examine the business logic** in the Python controllers
3. **Understand the module relationships**
4. **Plan customizations** for your specific needs

Built with ❤️ for cellphone store management.