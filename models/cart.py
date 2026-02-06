from datetime import datetime


class Cart:
    """
    Cart model to represent a shopping cart.
    """

    def __init__(self, user_id=None, items=None):
        """
        Initialize a new Cart.

        Args:
            user_id (int, optional): User ID associated with the cart. Defaults to None.
            items (dict, optional): Dictionary of product IDs and quantities. Defaults to None.
        """
        self.user_id = user_id
        self.items = items or {}  # {product_id: quantity}
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def add_item(self, product_id, quantity=1):
        """
        Add an item to the cart or increase its quantity.

        Args:
            product_id (int): Product ID to add
            quantity (int, optional): Quantity to add. Defaults to 1.
        """
        if str(product_id) in self.items:
            self.items[str(product_id)] += quantity
        else:
            self.items[str(product_id)] = quantity

        self.updated_at = datetime.now()

    def remove_item(self, product_id):
        """
        Remove an item from the cart.

        Args:
            product_id (int): Product ID to remove

        Returns:
            bool: True if item was removed, False if it wasn't in the cart
        """
        if str(product_id) in self.items:
            del self.items[str(product_id)]
            self.updated_at = datetime.now()
            return True
        return False

    def update_quantity(self, product_id, quantity):
        """
        Update the quantity of an item in the cart.

        Args:
            product_id (int): Product ID to update
            quantity (int): New quantity

        Returns:
            bool: True if quantity was updated, False if item wasn't in the cart
        """
        if str(product_id) in self.items:
            if quantity > 0:
                self.items[str(product_id)] = quantity
            else:
                del self.items[str(product_id)]

            self.updated_at = datetime.now()
            return True
        return False

    def clear(self):
        """Clear all items from the cart."""
        self.items = {}
        self.updated_at = datetime.now()

    def item_count(self):
        """Get the total number of items in the cart."""
        return sum(self.items.values())

    def to_dict(self):
        """Convert cart to dictionary for JSON serialization."""
        return {
            "user_id": self.user_id,
            "items": self.items,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Cart instance from a dictionary."""
        cart = cls(user_id=data.get("user_id"), items=data.get("items", {}))
        return cart

    @classmethod
    def from_session(cls, session_cart):
        """Create a Cart instance from session data."""
        return cls(items=session_cart)
