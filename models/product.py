from datetime import datetime


from datetime import datetime


class Product:
    """
    Product model to represent automotive parts and products.
    """

    def __init__(
        self,
        id,
        name,
        price,
        description,
        category,
        image,
        in_stock=True,
        quantity=0,
        brand=None,
        vehicle_compatibility=None,
    ):
        """
        Initialize a new Product.

        Args:
            id (int): Unique identifier for the product
            name (str): Product name
            price (float): Product price in GHS
            description (str): Product description
            category (str): Product category name
            image (str): Image filename
            in_stock (bool, optional): Whether the product is in stock. Defaults to True.
            quantity (int, optional): Current stock quantity. Defaults to 0.
            brand (str, optional): Brand name. Defaults to None.
            vehicle_compatibility (list, optional): List of compatible vehicles. Defaults to None.
        """
        self.id = id
        self.name = name
        self.price = float(price)
        self.description = description
        self.category = category
        self.image = image
        self.in_stock = in_stock
        self.quantity = quantity
        self.brand = brand
        self.vehicle_compatibility = vehicle_compatibility or []
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def is_in_stock(self):
        """Check if product is in stock."""
        return self.in_stock and self.quantity > 0

    def update_stock(self, quantity):
        """Update stock quantity and in_stock status."""
        self.quantity = quantity
        self.in_stock = quantity > 0
        self.updated_at = datetime.now()

    def to_dict(self):
        """Convert product to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "price": self.price,
            "description": self.description,
            "category": self.category,
            "image": self.image,
            "in_stock": self.in_stock,
            "quantity": self.quantity,
            "brand": self.brand,
            "vehicle_compatibility": self.vehicle_compatibility,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Product instance from a dictionary."""
        product = cls(
            id=data.get("id"),
            name=data.get("name"),
            price=data.get("price"),
            description=data.get("description"),
            category=data.get("category"),
            image=data.get("image"),
            in_stock=data.get("in_stock", True),
            quantity=data.get("quantity", 0),
            brand=data.get("brand"),
            vehicle_compatibility=data.get("vehicle_compatibility", []),
        )
        return product
        
    def __str__(self):
        """Return string representation of the product."""
        return self.name
