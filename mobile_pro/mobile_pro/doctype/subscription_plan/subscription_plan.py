import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now, get_datetime

class SubscriptionPlan(Document):
    def before_save(self):
        self.generate_plan_id()
        self.validate_pricing()
        self.validate_availability_dates()
    
    def generate_plan_id(self):
        """Generate unique plan ID if not exists"""
        if not self.plan_id:
            # Get the latest plan ID
            latest = frappe.db.sql("""
                SELECT plan_id 
                FROM `tabSubscription Plan` 
                WHERE plan_id LIKE 'PLAN-%' 
                ORDER BY creation DESC 
                LIMIT 1
            """)
            
            if latest:
                last_num = int(latest[0][0].split('-')[1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.plan_id = f"PLAN-{new_num:04d}"
    
    def validate_pricing(self):
        """Validate pricing structure"""
        if not self.monthly_price:
            frappe.throw(_("Monthly price is required"))
        
        # Calculate quarterly and annual prices if not set
        if not self.quarterly_price and self.monthly_price:
            self.quarterly_price = flt(self.monthly_price) * 3 * 0.95  # 5% discount
        
        if not self.annual_price and self.monthly_price:
            self.annual_price = flt(self.monthly_price) * 12 * 0.85  # 15% discount
    
    def validate_availability_dates(self):
        """Validate availability date range"""
        if self.available_from and self.available_until:
            if get_datetime(self.available_until) <= get_datetime(self.available_from):
                frappe.throw(_("Available until date must be after available from date"))
    
    def is_available(self):
        """Check if plan is currently available"""
        if self.status != "Active":
            return False
        
        today = get_datetime(now())
        
        if self.available_from and get_datetime(self.available_from) > today:
            return False
        
        if self.available_until and get_datetime(self.available_until) < today:
            return False
        
        # Check subscriber limit
        if self.max_subscribers:
            current_subscribers = frappe.db.count("Customer Subscription", {
                "subscription_plan": self.name,
                "subscription_status": ["in", ["Active", "Suspended"]]
            })
            
            if current_subscribers >= self.max_subscribers:
                return False
        
        return True
    
    def get_price_for_frequency(self, billing_frequency):
        """Get price based on billing frequency"""
        if billing_frequency == "Monthly":
            return self.monthly_price
        elif billing_frequency == "Quarterly":
            return self.quarterly_price or (self.monthly_price * 3)
        elif billing_frequency == "Annually":
            return self.annual_price or (self.monthly_price * 12)
        else:
            return self.monthly_price

@frappe.whitelist()
def get_available_plans(plan_type=None):
    """Get all available subscription plans"""
    filters = {"status": "Active"}
    
    if plan_type:
        filters["plan_type"] = plan_type
    
    plans = frappe.get_all("Subscription Plan",
        filters=filters,
        fields=["name", "plan_name", "plan_type", "monthly_price", "description", "features"]
    )
    
    # Filter by availability
    available_plans = []
    for plan in plans:
        plan_doc = frappe.get_doc("Subscription Plan", plan.name)
        if plan_doc.is_available():
            available_plans.append(plan)
    
    return available_plans

@frappe.whitelist()
def get_plan_pricing(plan_name, billing_frequency="Monthly"):
    """Get pricing for a specific plan and billing frequency"""
    plan = frappe.get_doc("Subscription Plan", plan_name)
    
    if not plan.is_available():
        return {"error": "Plan is not available"}
    
    price = plan.get_price_for_frequency(billing_frequency)
    
    # Apply discount if applicable
    if plan.discount_percentage:
        price = price * (1 - (plan.discount_percentage / 100))
    
    return {
        "plan_name": plan.plan_name,
        "billing_frequency": billing_frequency,
        "price": price,
        "setup_fee": plan.setup_fee or 0,
        "features": plan.features,
        "contract_duration_months": plan.contract_duration_months,
        "data_limit_gb": plan.data_limit_gb,
        "voice_minutes": plan.voice_minutes,
        "sms_limit": plan.sms_limit
    }

@frappe.whitelist()
def calculate_plan_comparison(plan_names):
    """Compare multiple subscription plans"""
    if isinstance(plan_names, str):
        plan_names = plan_names.split(",")
    
    comparison = []
    
    for plan_name in plan_names:
        try:
            plan = frappe.get_doc("Subscription Plan", plan_name.strip())
            
            comparison.append({
                "plan_name": plan.plan_name,
                "plan_type": plan.plan_type,
                "monthly_price": plan.monthly_price,
                "quarterly_price": plan.quarterly_price,
                "annual_price": plan.annual_price,
                "data_limit_gb": plan.data_limit_gb,
                "voice_minutes": plan.voice_minutes,
                "sms_limit": plan.sms_limit,
                "device_insurance_coverage": plan.device_insurance_coverage,
                "priority_support": plan.priority_support,
                "free_repairs_per_year": plan.free_repairs_per_year,
                "features": plan.features,
                "setup_fee": plan.setup_fee,
                "contract_duration_months": plan.contract_duration_months
            })
        except Exception as e:
            frappe.log_error(f"Error getting plan {plan_name}: {str(e)}")
    
    return comparison