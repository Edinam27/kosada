class Category:
    """
    Category model to represent product categories.
    """

    def __init__(self, id, name, description=None, image=None):
        """
        Initialize a new Category.

        Args:
            id (int): Unique identifier for the category
            name (str): Category name
            description (str, optional): Category description. Defaults to None.
            image (str, optional): Image filename. Defaults to None.
        """
        self.id = id
        self.name = name
        self.description = description
        self.image = image

    def to_dict(self):
        """Convert category to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "image": self.image,
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Category instance from a dictionary."""
        category = cls(
            id=data.get("id"),
            name=data.get("name"),
            description=data.get("description"),
            image=data.get("image"),
        )
        return category
        
    def __str__(self):
        """Return string representation of the category."""
        return self.name
