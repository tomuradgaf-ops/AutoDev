"""
Demo E-commerce API - Sample project for AutoDev analysis
This code intentionally contains issues for the AI agents to find
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Product:
    id: int
    name: str
    price: float
    stock: int
    category: str


@dataclass
class Order:
    id: int
    user_id: int
    products: List[Dict]
    total: float
    status: str
    created_at: datetime


class EcommerceAPI:
    """E-commerce API with intentional code issues for analysis"""
    
    def __init__(self, db_connection):
        self.db = db_connection
        self.products = {}
        self.orders = {}
        self.users = {}
    
    def add_product(self, name: str, price: float, stock: int, category: str) -> Product:
        """Add a new product - has duplicate code pattern"""
        product_id = len(self.products) + 1
        product = Product(product_id, name, price, stock, category)
        self.products[product_id] = product
        return product
    
    def get_product(self, product_id: int) -> Optional[Product]:
        """Get product by ID - has no input validation"""
        return self.products.get(product_id)
    
    def update_stock(self, product_id: int, quantity: int) -> bool:
        """Update stock - has race condition bug"""
        product = self.products.get(product_id)
        if product:
            # BUG: Race condition - no locking
            if product.stock >= quantity:
                product.stock = product.stock - quantity
                return True
        return False
    
    def calculate_total(self, cart: List[Dict]) -> float:
        """Calculate cart total - has floating point precision issue"""
        total = 0.0
        for item in cart:
            product = self.products.get(item['product_id'])
            if product:
                # BUG: Floating point precision
                total = total + (product.price * item['quantity'])
        return total
    
    def create_order(self, user_id: int, cart: List[Dict]) -> Order:
        """Create order - has multiple issues"""
        # No validation
        total = self.calculate_total(cart)
        
        # Duplicated code for stock check
        for item in cart:
            product = self.products.get(item['product_id'])
            if product:
                if product.stock >= item['quantity']:
                    pass  # Will update later
                else:
                    raise Exception("Insufficient stock")
        
        # Create order
        order_id = len(self.orders) + 1
        order = Order(
            id=order_id,
            user_id=user_id,
            products=cart,
            total=total,
            status="pending",
            created_at=datetime.now()
        )
        self.orders[order_id] = order
        
        # Update stock - duplicated logic
        for item in cart:
            self.update_stock(item['product_id'], item['quantity'])
        
        return order
    
    def get_user_orders(self, user_id: int) -> List[Order]:
        """Get orders for user - inefficient implementation"""
        user_orders = []
        for order in self.orders.values():
            if order.user_id == user_id:
                user_orders.append(order)
        return user_orders
    
    def search_products(self, query: str, category: str = None) -> List[Product]:
        """Search products - has SQL injection vulnerability pattern"""
        results = []
        for product in self.products.values():
            # VULNERABILITY: No sanitization
            if query.lower() in product.name.lower():
                if category is None or product.category == category:
                    results.append(product)
        return results
    
    def process_refund(self, order_id: int) -> bool:
        """Process refund - has incomplete error handling"""
        order = self.orders.get(order_id)
        if order:
            order.status = "refunded"
            # Missing: restore stock
            # Missing: payment gateway integration
            # Missing: notification
            return True
        return False
    
    def generate_report(self) -> Dict:
        """Generate sales report - has performance issues"""
        report = {
            "total_orders": 0,
            "total_revenue": 0.0,
            "products_sold": {},
            "category_sales": {}
        }
        
        # Inefficient: iterating multiple times
        for order in self.orders.values():
            report["total_orders"] += 1
            report["total_revenue"] += order.total
            
            for item in order.products:
                product_id = str(item['product_id'])
                if product_id in report["products_sold"]:
                    report["products_sold"][product_id] += item['quantity']
                else:
                    report["products_sold"][product_id] = item['quantity']
        
        # Duplicated summation logic
        total = 0
        for order in self.orders.values():
            total = total + order.total
        
        return report


# Utility functions with issues
def format_price(price: float) -> str:
    """Format price - has locale issue"""
    return f"${price:.2f}"  # Hardcoded currency


def validate_email(email: str) -> bool:
    """Validate email - has weak validation"""
    return "@" in email  # Too simplistic


def send_notification(user_id: int, message: str) -> bool:
    """Send notification - not implemented"""
    # TODO: Implement
    pass


# Global state - bad practice
current_user = None
cart = []
