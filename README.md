# 📱 Mobile Pro - Comprehensive Cellphone Retail Store Management System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Frappe Framework](https://img.shields.io/badge/framework-Frappe-orange.svg)](https://frappeframework.com/)

**Mobile Pro** is a comprehensive, enterprise-grade cellphone retail store management system built on the Frappe Framework. It provides complete business automation for mobile device retailers, from point-of-sale to customer service.

## 🚀 **Quick Demo** 

**Try it locally on your Mac:**
```bash
git clone https://github.com/zishas1/cellstore_pro.git
cd cellstore_pro
python3 setup_local.py
./run_mobile_pro.sh
# Open http://localhost:5000
```

## ✅ **Completed Modules**

### 🛒 **Advanced POS System**
- ✅ **Real-time inventory tracking** with automatic stock updates
- ✅ **Serial number management** throughout device lifecycle  
- ✅ **Commission calculations** for sales representatives
- ✅ **Multiple payment methods** (Cash, Card, Mobile, Store Credit)
- ✅ **Walk-in customer handling** with automatic customer creation
- ✅ **Barcode scanning** integration ready
- ✅ **Receipt generation** and transaction history

### 🔧 **Device Repair Management** 
- ✅ **Complete repair lifecycle** from intake to delivery
- ✅ **Technician assignment** and workload management
- ✅ **Cost estimation** with parts and labor tracking
- ✅ **Customer notifications** for status updates
- ✅ **Warranty management** with period tracking
- ✅ **Priority handling** (Low, Medium, High, Urgent)
- ✅ **Repair status workflow** with validation

### 📱 **Device Rental System**
- ✅ **Rental contracts** with terms and conditions
- ✅ **Security deposit** management and refund processing
- ✅ **Late fee calculations** with automatic overdue detection
- ✅ **Device condition** monitoring (in/out)
- ✅ **Rental extensions** and early termination handling
- ✅ **Multi-device rentals** per agreement
- ✅ **Damage assessment** and billing

### 📋 **Subscription Management**
- ✅ **Service plan management** (Data, Voice, SMS, Insurance)
- ✅ **Usage limit monitoring** with overage alerts
- ✅ **Auto-renewal processing** with billing automation
- ✅ **Plan upgrades/downgrades** with prorated billing
- ✅ **Contract duration** tracking and expiration management
- ✅ **Multi-tier pricing** (Monthly, Quarterly, Annual)
- ✅ **Device insurance** integration

### 🎧 **Customer Support Ticketing**
- ✅ **Multi-level escalation** (Level 1-3, Management)
- ✅ **Response time tracking** with SLA monitoring
- ✅ **Customer satisfaction** rating system
- ✅ **Communication logging** with full history
- ✅ **Priority handling** (Low to Critical)
- ✅ **Category classification** (Technical, Billing, etc.)
- ✅ **Related record linking** (Repairs, Rentals, Subscriptions)

## 🚧 **In Development**

### 📋 **Internal Task Management**
- Task assignment and tracking
- Project management integration
- Team collaboration tools
- Performance metrics

### 👥 **Sales Agent Portal**
- Personal dashboard with metrics
- Commission tracking and reports
- Customer interaction history
- Performance analytics

### 🏠 **Customer Portal**
- Account management interface
- Service history and status
- Bill payment and history
- Support ticket submission

### 📊 **Business Intelligence**
- Real-time dashboards
- Sales analytics and forecasting
- Performance KPIs
- Custom report builder

## 🏗️ **Technical Architecture**

### **Framework & Technology**
- **Backend**: Python 3.8+ with Frappe Framework structure
- **Frontend**: HTML5, CSS3, JavaScript (Flask demo interface)
- **Database**: MariaDB/MySQL compatible schema design
- **API**: RESTful endpoints with JSON responses
- **Security**: Role-based permissions and access control

### **Custom DocTypes** (8 Created)
1. **Mobile Pro POS** - Point of sale transactions
2. **Mobile Pro POS Item** - Transaction line items  
3. **Device Repair** - Repair order management
4. **Device Rental** - Equipment rental tracking
5. **Rental Item** - Rental agreement line items
6. **Subscription Plan** - Service plan definitions
7. **Customer Subscription** - Customer subscription tracking
8. **Customer Support Ticket** - Support case management

### **Business Logic Features**
- 🔄 **Automated workflows** with status transitions
- 🆔 **Unique ID generation** for all document types
- 💰 **Commission calculations** with configurable rates
- 📦 **Serial number lifecycle** management
- 📊 **Usage monitoring** with limit enforcement
- ⏰ **SLA tracking** for support and repairs
- 💸 **Automated billing** for rentals and subscriptions
- 🔔 **Notification system** for customer updates

## 📦 **Installation**

### **Quick Setup (macOS)**
```bash
# Clone the repository
git clone https://github.com/zishas1/cellstore_pro.git
cd cellstore_pro

# Run automated setup
python3 setup_local.py

# Start the system
./run_mobile_pro.sh

# Access the web interface
open http://localhost:5000
```

### **Manual Setup**
```bash
# Create virtual environment
python3 -m venv mobile_pro_env
source mobile_pro_env/bin/activate

# Install dependencies
pip install flask

# Run the demo server
python3 demo_server.py
```

### **Full Frappe Installation**
```bash
# Install Frappe Bench
pip install frappe-bench

# Create new site
bench new-site cellstore.local
bench get-app mobile_pro .
bench --site cellstore.local install-app mobile_pro
```

## 🌐 **Web Interface**

### **Demo Pages**
- **Home** (`/`) - System overview and module status
- **Data Models** (`/doctypes`) - Complete database schema
- **API Stats** (`/api/stats`) - System metrics and statistics

### **Key Features**
- 📱 **Responsive design** for desktop and mobile
- 🎨 **Modern UI** with intuitive navigation
- 📊 **Real-time data** visualization
- 🔍 **Searchable documentation** for all DocTypes

## 📊 **Business Metrics**

The system tracks comprehensive business metrics:

### **Sales Metrics**
- Daily/Monthly revenue
- Commission tracking
- Product performance
- Sales representative analytics

### **Operational Metrics**  
- Repair turnaround times
- Rental utilization rates
- Customer satisfaction scores
- Support ticket resolution times

### **Financial Metrics**
- Subscription recurring revenue
- Outstanding payments
- Profit margins by product
- Cost analysis for repairs

## 🔐 **Security & Permissions**

### **Role-Based Access Control**
- **System Manager** - Full system access
- **Store Manager** - Store operations and reports  
- **Sales Person** - POS and customer management
- **Technician** - Repair order management
- **Support Agent** - Customer service tickets
- **Cashier** - Limited POS access

### **Data Protection**
- Field-level permissions
- Document sharing controls
- Audit trail logging
- Data encryption ready

## 🛠 **Development**

### **Adding Custom Features**
The system is designed for easy customization:

```python
# Example: Custom validation in device_rental.py
def validate_rental_dates(self):
    if self.rental_end_date <= self.rental_start_date:
        frappe.throw("End date must be after start date")
```

### **API Integration**
```python
# Example: Get rental statistics
@frappe.whitelist()
def get_rental_statistics():
    return {
        "active_rentals": frappe.db.count("Device Rental", {"status": "Active"}),
        "total_revenue": frappe.db.sql("SELECT SUM(amount_paid) FROM `tabDevice Rental`")[0][0]
    }
```

## 📝 **Documentation**

- **[Installation Guide](INSTALL_MAC.md)** - Complete setup instructions
- **[API Documentation](mobile_pro/README.md)** - Endpoint specifications  
- **[DocType Reference](mobile_pro/mobile_pro/doctype/)** - Data model documentation
- **[Business Logic](mobile_pro/mobile_pro/doctype/*/**.py)** - Controller documentation

## 🎯 **Use Cases**

### **Perfect For:**
- 📱 Cellphone retail stores
- 🔧 Device repair shops
- 📋 Equipment rental businesses
- 🏢 Mobile service providers
- 🛍️ Electronics retailers

### **Scalability:**
- **Small stores** - Single location with 1-5 employees
- **Medium chains** - Multiple locations with centralized management
- **Large enterprises** - Corporate chains with advanced analytics

## 🤝 **Contributing**

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### **Development Setup**
```bash
git clone https://github.com/zishas1/cellstore_pro.git
cd cellstore_pro
python3 -m venv dev_env
source dev_env/bin/activate
pip install -r requirements.txt
```

## 📄 **License**

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 **Support**

- **Documentation**: Check our comprehensive guides
- **Issues**: [GitHub Issues](https://github.com/zishas1/cellstore_pro/issues)
- **Community**: Join our discussions

---

**Mobile Pro** - Built with ❤️ for cellphone store management

*Empowering retail businesses with comprehensive digital solutions*
