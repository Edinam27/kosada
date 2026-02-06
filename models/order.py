from datetime import datetime
import uuid


class Order:
    """
    Order model to represent customer orders.
    """

    STATUS_PENDING = "pending"
    STATUS_PAID = "paid"
    STATUS_PROCESSING = "processing"
    STATUS_SHIPPED = "shipped"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    PAYMENT_MOMO = "mobile_money"
    PAYMENT_CARD = "card"
    PAYMENT_POD = "pay_on_delivery"

    def __init__(
        self,
        id=None,
        user_id=None,
        items=None,
        total_amount=0,
        shipping_address=None,
        billing_address=None,
        payment_method=None,
        payment_status="pending",
        order_status="pending",
        tracking_number=None,
    ):
        """
        Initialize a new Order.

        Args:
            id (str, optional): Unique identifier for the order. Defaults to None.
            user_id (int, optional): User ID associated with the order. Defaults to None.
            items (list, optional): List of order items. Defaults to None.
            total_amount (float, optional): Total order amount. Defaults to 0.
            shipping_address (dict, optional): Shipping address. Defaults to None.
            billing_address (dict, optional): Billing address. Defaults to None.
            payment_method (str, optional): Payment method used. Defaults to None.
            payment_status (str, optional): Payment status. Defaults to 'pending'.
            order_status (str, optional): Order status. Defaults to 'pending'.
            tracking_number (str, optional): Shipping tracking number. Defaults to None.
        """
        self.id = id if id else f"ORD-{uuid.uuid4().hex[:8].upper()}"
        self.user_id = user_id
        self.items = items or []
        self.total_amount = float(total_amount)
        self.shipping_address = shipping_address or {}
        self.billing_address = billing_address or {}
        self.payment_method = payment_method
        self.payment_status = payment_status
        self.order_status = order_status
        self.tracking_number = tracking_number
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def add_item(self, product_id, quantity, price, product_name):
        """Add an item to the order."""
        item = {
            "product_id": product_id,
            "quantity": quantity,
            "price": price,
            "product_name": product_name,
            "subtotal": quantity * price,
        }
        self.items.append(item)
        self._recalculate_total()

    def remove_item(self, product_id):
        """Remove an item from the order."""
        self.items = [item for item in self.items if item["product_id"] != product_id]
        self._recalculate_total()

    def _recalculate_total(self):
        """Recalculate the order total."""
        self.total_amount = sum(item["subtotal"] for item in self.items)

    def update_status(self, status):
        """Update the order status."""
        self.order_status = status
        self.updated_at = datetime.now()

    def update_payment_status(self, status):
        """Update the payment status."""
        self.payment_status = status
        self.updated_at = datetime.now()

    def to_dict(self):
        """Convert order to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "items": self.items,
            "total_amount": self.total_amount,
            "shipping_address": self.shipping_address,
            "billing_address": self.billing_address,
            "payment_method": self.payment_method,
            "payment_status": self.payment_status,
            "order_status": self.order_status,
            "tracking_number": self.tracking_number,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Create an Order instance from a dictionary."""
        order = cls(
            id=data.get("id"),
            user_id=data.get("user_id"),
            items=data.get("items", []),
            total_amount=data.get("total_amount", 0),
            shipping_address=data.get("shipping_address", {}),
            billing_address=data.get("billing_address", {}),
            payment_method=data.get("payment_method"),
            payment_status=data.get("payment_status", "pending"),
            order_status=data.get("order_status", "pending"),
            tracking_number=data.get("tracking_number"),
        )
        return order
