import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now, add_days, get_datetime, add_months

class CustomerSubscription(Document):
    def before_save(self):
        self.generate_subscription_id()
        self.fetch_plan_details()
        self.calculate_end_date()
        self.calculate_next_billing_date()
        self.calculate_outstanding_amount()
    
    def generate_subscription_id(self):
        """Generate unique subscription ID if not exists"""
        if not self.subscription_id:
            # Get the latest subscription ID
            latest = frappe.db.sql("""
                SELECT subscription_id 
                FROM `tabCustomer Subscription` 
                WHERE subscription_id LIKE 'SUB-%' 
                ORDER BY creation DESC 
                LIMIT 1
            """)
            
            if latest:
                last_num = int(latest[0][0].split('-')[1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.subscription_id = f"SUB-{new_num:06d}"
    
    def fetch_plan_details(self):
        """Fetch details from the subscription plan"""
        if self.subscription_plan:
            plan = frappe.get_doc("Subscription Plan", self.subscription_plan)
            
            # Set billing details from plan
            self.billing_frequency = plan.billing_frequency
            self.contract_duration_months = plan.contract_duration_months
            self.monthly_amount = plan.monthly_price
            
            # Set service limits
            self.data_limit_gb = plan.data_limit_gb
            self.voice_limit_minutes = plan.voice_minutes
            self.sms_limit = plan.sms_limit
            
            # Set insurance if plan includes it
            if plan.device_insurance_coverage:
                self.device_insurance_active = 1
    
    def calculate_end_date(self):
        """Calculate subscription end date based on contract duration"""
        if self.start_date and self.contract_duration_months:
            self.end_date = add_months(self.start_date, self.contract_duration_months)
    
    def calculate_next_billing_date(self):
        """Calculate next billing date based on frequency"""
        if self.start_date and self.billing_frequency:
            if self.billing_frequency == "Monthly":
                self.next_billing_date = add_months(self.start_date, 1)
            elif self.billing_frequency == "Quarterly":
                self.next_billing_date = add_months(self.start_date, 3)
            elif self.billing_frequency == "Annually":
                self.next_billing_date = add_months(self.start_date, 12)
    
    def calculate_outstanding_amount(self):
        """Calculate outstanding amount"""
        if self.billing_frequency == "Monthly":
            billing_amount = self.monthly_amount
        elif self.billing_frequency == "Quarterly":
            billing_amount = self.monthly_amount * 3
        elif self.billing_frequency == "Annually":
            billing_amount = self.monthly_amount * 12
        else:
            billing_amount = self.monthly_amount
        
        # Apply discount if any
        if self.discount_applied:
            billing_amount = billing_amount * (1 - (self.discount_applied / 100))
        
        self.outstanding_amount = billing_amount - flt(self.total_amount_paid)
    
    def on_submit(self):
        """Actions on subscription activation"""
        self.subscription_status = "Active"
        self.activation_date = now()
        self.create_initial_billing()
    
    def create_initial_billing(self):
        """Create initial billing entry"""
        # This would integrate with ERPNext's billing system
        # For now, we'll log the billing requirement
        billing_entry = {
            "subscription_id": self.name,
            "customer": self.customer,
            "amount": self.outstanding_amount,
            "due_date": self.next_billing_date,
            "billing_type": "Initial"
        }
        
        frappe.log_error(f"Billing entry created: {billing_entry}")
    
    def process_usage(self, usage_type, amount):
        """Process usage for data, voice, or SMS"""
        if usage_type == "data":
            self.current_usage_data_gb += flt(amount)
            if self.data_limit_gb and self.current_usage_data_gb > self.data_limit_gb:
                return {"status": "exceeded", "limit": self.data_limit_gb}
        
        elif usage_type == "voice":
            self.current_usage_voice_minutes += int(amount)
            if self.voice_limit_minutes and self.current_usage_voice_minutes > self.voice_limit_minutes:
                return {"status": "exceeded", "limit": self.voice_limit_minutes}
        
        elif usage_type == "sms":
            self.current_usage_sms += int(amount)
            if self.sms_limit and self.current_usage_sms > self.sms_limit:
                return {"status": "exceeded", "limit": self.sms_limit}
        
        self.save()
        return {"status": "success", "current_usage": getattr(self, f"current_usage_{usage_type}_{'gb' if usage_type == 'data' else 'minutes' if usage_type == 'voice' else ''}")}
    
    def reset_monthly_usage(self):
        """Reset usage counters for new billing cycle"""
        self.current_usage_data_gb = 0
        self.current_usage_voice_minutes = 0
        self.current_usage_sms = 0
        self.save()
    
    def suspend_subscription(self, reason=""):
        """Suspend the subscription"""
        self.subscription_status = "Suspended"
        if reason:
            self.internal_notes = f"{self.internal_notes or ''}\nSuspended: {reason} on {now()}"
        self.save()
    
    def cancel_subscription(self, reason=""):
        """Cancel the subscription"""
        self.subscription_status = "Cancelled"
        self.cancellation_reason = reason
        
        # Calculate any cancellation fees
        plan = frappe.get_doc("Subscription Plan", self.subscription_plan)
        if plan.cancellation_fee:
            self.outstanding_amount += plan.cancellation_fee
        
        self.save()

@frappe.whitelist()
def get_subscription_statistics():
    """Get subscription statistics for dashboard"""
    stats = {}
    
    # Count by status
    status_counts = frappe.db.sql("""
        SELECT subscription_status, COUNT(*) as count
        FROM `tabCustomer Subscription`
        GROUP BY subscription_status
    """, as_dict=True)
    
    stats['status_breakdown'] = {item['subscription_status']: item['count'] for item in status_counts}
    
    # Revenue statistics
    revenue_stats = frappe.db.sql("""
        SELECT 
            SUM(total_amount_paid) as total_revenue,
            SUM(outstanding_amount) as outstanding_revenue,
            COUNT(*) as total_subscriptions,
            AVG(monthly_amount) as avg_monthly_revenue
        FROM `tabCustomer Subscription`
        WHERE subscription_status IN ('Active', 'Suspended')
    """, as_dict=True)
    
    stats['revenue_stats'] = revenue_stats[0] if revenue_stats else {}
    
    # Plan popularity
    plan_stats = frappe.db.sql("""
        SELECT sp.plan_name, COUNT(cs.name) as subscriber_count
        FROM `tabCustomer Subscription` cs
        JOIN `tabSubscription Plan` sp ON cs.subscription_plan = sp.name
        WHERE cs.subscription_status = 'Active'
        GROUP BY cs.subscription_plan
        ORDER BY subscriber_count DESC
    """, as_dict=True)
    
    stats['plan_popularity'] = plan_stats
    
    return stats

@frappe.whitelist()
def check_expiring_subscriptions(days_ahead=30):
    """Check for subscriptions expiring soon"""
    future_date = add_days(now(), days_ahead)
    
    expiring_subscriptions = frappe.get_all("Customer Subscription",
        filters={
            "subscription_status": "Active",
            "end_date": ["<=", future_date],
            "auto_renewal": 0
        },
        fields=["name", "subscription_id", "customer", "end_date", "monthly_amount"]
    )
    
    return expiring_subscriptions

@frappe.whitelist()
def process_auto_renewals():
    """Process automatic renewals for subscriptions"""
    today = now()
    
    # Get subscriptions due for renewal
    auto_renewals = frappe.get_all("Customer Subscription",
        filters={
            "subscription_status": "Active",
            "end_date": ["<=", today],
            "auto_renewal": 1
        },
        fields=["name"]
    )
    
    renewed_count = 0
    failed_renewals = []
    
    for subscription in auto_renewals:
        try:
            sub_doc = frappe.get_doc("Customer Subscription", subscription.name)
            
            # Extend subscription
            sub_doc.start_date = sub_doc.end_date
            sub_doc.calculate_end_date()
            sub_doc.calculate_next_billing_date()
            sub_doc.reset_monthly_usage()
            
            # Create billing entry for renewal
            sub_doc.create_initial_billing()
            
            sub_doc.save()
            renewed_count += 1
            
        except Exception as e:
            failed_renewals.append({
                "subscription": subscription.name,
                "error": str(e)
            })
            frappe.log_error(f"Auto-renewal failed for {subscription.name}: {str(e)}")
    
    return {
        "success": True,
        "renewed_count": renewed_count,
        "failed_renewals": failed_renewals
    }

@frappe.whitelist()
def check_usage_limits():
    """Check for subscriptions exceeding usage limits"""
    exceeded_subscriptions = []
    
    # Check data usage
    data_exceeded = frappe.db.sql("""
        SELECT name, subscription_id, customer, current_usage_data_gb, data_limit_gb
        FROM `tabCustomer Subscription`
        WHERE subscription_status = 'Active'
        AND data_limit_gb > 0
        AND current_usage_data_gb > data_limit_gb
    """, as_dict=True)
    
    for sub in data_exceeded:
        exceeded_subscriptions.append({
            "subscription_id": sub.subscription_id,
            "customer": sub.customer,
            "limit_type": "Data",
            "usage": f"{sub.current_usage_data_gb} GB",
            "limit": f"{sub.data_limit_gb} GB"
        })
    
    # Check voice usage
    voice_exceeded = frappe.db.sql("""
        SELECT name, subscription_id, customer, current_usage_voice_minutes, voice_limit_minutes
        FROM `tabCustomer Subscription`
        WHERE subscription_status = 'Active'
        AND voice_limit_minutes > 0
        AND current_usage_voice_minutes > voice_limit_minutes
    """, as_dict=True)
    
    for sub in voice_exceeded:
        exceeded_subscriptions.append({
            "subscription_id": sub.subscription_id,
            "customer": sub.customer,
            "limit_type": "Voice",
            "usage": f"{sub.current_usage_voice_minutes} minutes",
            "limit": f"{sub.voice_limit_minutes} minutes"
        })
    
    return exceeded_subscriptions

@frappe.whitelist()
def upgrade_subscription(subscription_id, new_plan, effective_date=None):
    """Upgrade customer subscription to a new plan"""
    subscription = frappe.get_doc("Customer Subscription", subscription_id)
    old_plan = subscription.subscription_plan
    
    # Validate new plan
    new_plan_doc = frappe.get_doc("Subscription Plan", new_plan)
    if not new_plan_doc.is_available():
        return {"error": "New plan is not available"}
    
    # Calculate prorated charges
    effective_date = effective_date or now()
    
    # Update subscription
    subscription.subscription_plan = new_plan
    subscription.fetch_plan_details()
    
    # Recalculate billing
    subscription.calculate_next_billing_date()
    subscription.calculate_outstanding_amount()
    
    subscription.internal_notes = f"{subscription.internal_notes or ''}\nUpgraded from {old_plan} to {new_plan} on {effective_date}"
    subscription.save()
    
    return {
        "success": True,
        "message": f"Subscription upgraded from {old_plan} to {new_plan}",
        "new_monthly_amount": subscription.monthly_amount
    }