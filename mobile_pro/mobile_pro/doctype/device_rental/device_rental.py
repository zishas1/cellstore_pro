import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, now, add_days, get_datetime, date_diff, add_months
from datetime import datetime, timedelta

class DeviceRental(Document):
    def before_save(self):
        self.generate_rental_id()
        self.calculate_rental_end_date()
        self.calculate_totals()
        self.validate_dates()
        self.check_device_availability()
    
    def generate_rental_id(self):
        """Generate unique rental ID if not exists"""
        if not self.rental_id:
            # Get the latest rental ID
            latest = frappe.db.sql("""
                SELECT rental_id 
                FROM `tabDevice Rental` 
                WHERE rental_id LIKE 'RENT-%' 
                ORDER BY creation DESC 
                LIMIT 1
            """)
            
            if latest:
                last_num = int(latest[0][0].split('-')[1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            self.rental_id = f"RENT-{new_num:05d}"
    
    def calculate_rental_end_date(self):
        """Calculate rental end date based on start date and period"""
        if self.rental_start_date and self.rental_period_months:
            self.rental_end_date = add_months(self.rental_start_date, self.rental_period_months)
            # Set next payment date (typically monthly)
            if not self.next_payment_date:
                self.next_payment_date = add_months(self.rental_start_date, 1)
    
    def calculate_totals(self):
        """Calculate total amounts and outstanding balance"""
        # Calculate total monthly fees
        total_rental = flt(self.monthly_rental_fee) * flt(self.rental_period_months)
        
        # Add security deposit and any fees
        self.total_amount_due = total_rental + flt(self.security_deposit)
        
        # Calculate outstanding balance
        self.outstanding_balance = flt(self.total_amount_due) - flt(self.amount_paid)
    
    def validate_dates(self):
        """Validate date relationships"""
        if self.rental_end_date and self.rental_start_date:
            if get_datetime(self.rental_end_date) <= get_datetime(self.rental_start_date):
                frappe.throw(_("Rental end date must be after start date"))
        
        if self.actual_return_date and self.rental_start_date:
            if get_datetime(self.actual_return_date) < get_datetime(self.rental_start_date):
                frappe.throw(_("Return date cannot be before rental start date"))
    
    def check_device_availability(self):
        """Check if devices are available for rental"""
        for device in self.devices:
            if device.serial_number:
                # Check if device is currently rented
                existing_rental = frappe.db.exists("Device Rental", {
                    "rental_status": ["in", ["Active", "Overdue"]],
                    "name": ["!=", self.name]
                })
                
                if existing_rental:
                    # Check if this specific device is in an active rental
                    device_in_use = frappe.db.sql("""
                        SELECT parent FROM `tabRental Item` 
                        WHERE serial_number = %s 
                        AND parent IN (
                            SELECT name FROM `tabDevice Rental` 
                            WHERE rental_status IN ('Active', 'Overdue')
                            AND name != %s
                        )
                    """, (device.serial_number, self.name))
                    
                    if device_in_use:
                        frappe.throw(_(f"Device {device.serial_number} is currently rented out"))
    
    def on_submit(self):
        """Actions to perform on rental submission"""
        self.update_device_status()
        self.create_payment_schedule()
    
    def on_cancel(self):
        """Actions to perform on rental cancellation"""
        self.return_devices_to_stock()
    
    def update_device_status(self):
        """Update device/serial number status to rented"""
        for device in self.devices:
            if device.serial_number:
                # Update serial number tracking
                serial_doc = frappe.db.exists("Serial Number Tracking", {
                    "serial_number": device.serial_number
                })
                
                if serial_doc:
                    frappe.db.set_value("Serial Number Tracking", serial_doc, {
                        "status": "Rented",
                        "customer": self.customer,
                        "rental_start_date": self.rental_start_date
                    })
    
    def return_devices_to_stock(self):
        """Return devices to available stock"""
        for device in self.devices:
            if device.serial_number:
                serial_doc = frappe.db.exists("Serial Number Tracking", {
                    "serial_number": device.serial_number
                })
                
                if serial_doc:
                    frappe.db.set_value("Serial Number Tracking", serial_doc, {
                        "status": "In Stock",
                        "customer": "",
                        "rental_start_date": ""
                    })
    
    def create_payment_schedule(self):
        """Create payment schedule for the rental"""
        if self.rental_period_months > 1:
            # Create payment entries for each month
            current_date = get_datetime(self.rental_start_date)
            
            for month in range(self.rental_period_months):
                payment_date = add_months(current_date, month + 1)
                
                # Create payment entry (this could be a separate doctype)
                payment_entry = {
                    "rental_id": self.name,
                    "due_date": payment_date,
                    "amount": self.monthly_rental_fee,
                    "status": "Pending",
                    "payment_type": "Monthly Rental"
                }
                
                # Log for now, in production you'd create actual payment records
                frappe.log_error(f"Payment scheduled: {payment_entry}")
    
    def process_return(self, return_date, condition_assessment, damage_notes=""):
        """Process device return"""
        self.actual_return_date = return_date
        self.device_condition_in = condition_assessment
        self.damage_notes = damage_notes
        
        # Calculate any additional charges
        additional_charges = self.calculate_return_charges()
        
        # Update status
        if condition_assessment in ["Damaged"]:
            self.rental_status = "Damaged"
        else:
            self.rental_status = "Returned"
        
        # Update device statuses
        for device in self.devices:
            device.condition_in = condition_assessment
            if damage_notes:
                device.damage_notes = damage_notes
        
        # Return devices to stock
        self.return_devices_to_stock()
        
        # Process deposit refund if applicable
        if not additional_charges and self.deposit_paid:
            self.deposit_refunded = 1
        
        self.save()
        
        return {
            "success": True,
            "additional_charges": additional_charges,
            "deposit_refunded": self.deposit_refunded
        }
    
    def calculate_return_charges(self):
        """Calculate additional charges on return"""
        additional_charges = 0
        
        # Late return fee
        if self.actual_return_date and self.rental_end_date:
            if get_datetime(self.actual_return_date) > get_datetime(self.rental_end_date):
                late_days = date_diff(self.actual_return_date, self.rental_end_date)
                additional_charges += late_days * flt(self.late_fee_per_day)
        
        # Damage assessment fee
        if self.device_condition_in in ["Poor", "Damaged"]:
            additional_charges += flt(self.damage_assessment_fee)
        
        return additional_charges

@frappe.whitelist()
def get_rental_statistics():
    """Get rental statistics for dashboard"""
    stats = {}
    
    # Count by status
    status_counts = frappe.db.sql("""
        SELECT rental_status, COUNT(*) as count
        FROM `tabDevice Rental`
        GROUP BY rental_status
    """, as_dict=True)
    
    stats['status_breakdown'] = {item['rental_status']: item['count'] for item in status_counts}
    
    # Active rentals
    active_rentals = frappe.db.count("Device Rental", {"rental_status": "Active"})
    stats['active_rentals'] = active_rentals
    
    # Overdue rentals
    overdue_rentals = frappe.db.count("Device Rental", {"rental_status": "Overdue"})
    stats['overdue_rentals'] = overdue_rentals
    
    # Revenue statistics
    revenue_stats = frappe.db.sql("""
        SELECT 
            SUM(amount_paid) as total_revenue,
            SUM(outstanding_balance) as outstanding_amount,
            COUNT(*) as total_rentals
        FROM `tabDevice Rental`
        WHERE rental_status != 'Cancelled'
    """, as_dict=True)
    
    stats['revenue_stats'] = revenue_stats[0] if revenue_stats else {}
    
    # Average rental period
    avg_period = frappe.db.sql("""
        SELECT AVG(rental_period_months) as avg_months
        FROM `tabDevice Rental`
        WHERE rental_status != 'Cancelled'
    """)
    
    stats['average_rental_period'] = round(avg_period[0][0], 1) if avg_period[0][0] else 0
    
    return stats

@frappe.whitelist()
def check_overdue_rentals():
    """Check and update overdue rentals"""
    today = now()
    
    # Find rentals that are past due date
    overdue_rentals = frappe.get_all("Device Rental",
        filters={
            "rental_status": "Active",
            "rental_end_date": ["<", today]
        },
        fields=["name", "rental_id", "customer", "rental_end_date"]
    )
    
    updated_count = 0
    for rental in overdue_rentals:
        # Update status to overdue
        frappe.db.set_value("Device Rental", rental.name, "rental_status", "Overdue")
        updated_count += 1
        
        # Send notification to customer
        send_overdue_notification(rental)
    
    return {
        "success": True,
        "overdue_count": updated_count,
        "message": f"Updated {updated_count} rentals to overdue status"
    }

def send_overdue_notification(rental):
    """Send overdue notification to customer"""
    try:
        # Create communication record
        comm = frappe.new_doc("Communication")
        comm.communication_type = "Notification"
        comm.subject = f"Rental Overdue - {rental.rental_id}"
        comm.content = f"""
            Dear Customer,
            
            Your device rental {rental.rental_id} is now overdue.
            
            Original return date: {rental.rental_end_date}
            
            Please return the device(s) immediately to avoid additional charges.
            Late fees may apply as per your rental agreement.
            
            Contact us to arrange immediate return.
            
            Mobile Pro Team
        """
        comm.reference_doctype = "Device Rental"
        comm.reference_name = rental.name
        comm.save()
    except Exception as e:
        frappe.log_error(f"Failed to send overdue notification: {str(e)}")

@frappe.whitelist()
def extend_rental(rental_id, additional_months, new_monthly_fee=None):
    """Extend rental period"""
    rental = frappe.get_doc("Device Rental", rental_id)
    
    # Update rental period and end date
    rental.rental_period_months += additional_months
    rental.rental_end_date = add_months(rental.rental_end_date, additional_months)
    
    # Update monthly fee if provided
    if new_monthly_fee:
        rental.monthly_rental_fee = new_monthly_fee
    
    # Recalculate totals
    additional_amount = flt(rental.monthly_rental_fee) * additional_months
    rental.total_amount_due += additional_amount
    rental.outstanding_balance += additional_amount
    
    rental.save()
    
    return {
        "success": True,
        "message": f"Rental extended by {additional_months} months",
        "new_end_date": rental.rental_end_date,
        "additional_amount": additional_amount
    }

@frappe.whitelist()
def get_available_devices_for_rental():
    """Get devices available for rental"""
    # Get items that are rental-enabled
    available_items = frappe.db.sql("""
        SELECT i.name, i.item_name, i.item_group, snt.serial_number, snt.status
        FROM `tabItem` i
        LEFT JOIN `tabSerial Number Tracking` snt ON snt.item_code = i.name
        WHERE i.disabled = 0 
        AND (snt.status = 'In Stock' OR snt.status IS NULL)
        AND i.item_group IN ('Phones', 'Tablets', 'Accessories')
        ORDER BY i.item_group, i.item_name
    """, as_dict=True)
    
    return available_items

@frappe.whitelist()
def calculate_rental_quote(item_code, rental_period_months, start_date):
    """Calculate rental quote for customer"""
    item = frappe.get_doc("Item", item_code)
    
    # Get rental rates (this could be stored in item master or separate rate card)
    monthly_rate = getattr(item, 'rental_rate_monthly', 0) or item.standard_rate * 0.1  # 10% of selling price
    security_deposit = getattr(item, 'rental_deposit', 0) or item.standard_rate * 0.3  # 30% of selling price
    
    total_rental_cost = monthly_rate * rental_period_months
    total_cost = total_rental_cost + security_deposit
    
    return {
        "item_name": item.item_name,
        "monthly_rate": monthly_rate,
        "security_deposit": security_deposit,
        "total_rental_cost": total_rental_cost,
        "total_cost": total_cost,
        "rental_period_months": rental_period_months,
        "estimated_end_date": add_months(start_date, rental_period_months)
    }