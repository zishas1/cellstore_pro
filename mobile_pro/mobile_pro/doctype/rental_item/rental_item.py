import frappe
from frappe.model.document import Document

class RentalItem(Document):
    def before_save(self):
        self.fetch_item_details()
    
    def fetch_item_details(self):
        """Fetch item details when item code is selected"""
        if self.item_code:
            item = frappe.get_doc("Item", self.item_code)
            self.item_name = item.item_name
            
            # Set device details if available
            if hasattr(item, 'brand'):
                self.device_brand = item.brand
            
            # Get device model from item attributes or custom fields
            if hasattr(item, 'model'):
                self.device_model = item.model
            elif hasattr(item, 'item_model'):
                self.device_model = item.item_model
            
            # Set rental rates if not already set
            if not self.monthly_rate and hasattr(item, 'rental_rate_monthly'):
                self.monthly_rate = item.rental_rate_monthly
            elif not self.monthly_rate and item.standard_rate:
                # Default to 10% of selling price as monthly rental rate
                self.monthly_rate = item.standard_rate * 0.1
            
            # Set daily rate as 1/30th of monthly rate
            if self.monthly_rate and not self.daily_rate:
                self.daily_rate = self.monthly_rate / 30