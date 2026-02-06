from datetime import datetime


from datetime import datetime


class CarModel:
    """
    CarModel model to represent vehicle makes and models.
    """

    def __init__(self, id, make, model, year_start, year_end=None, engine_types=None, notes=None):
        """
        Initialize a new CarModel.

        Args:
            id (int): Unique identifier for the car model
            make (str): Vehicle manufacturer (e.g., Toyota, Honda)
            model (str): Vehicle model name (e.g., Camry, Civic)
            year_start (int): Starting year for this model
            year_end (int, optional): Ending year for this model. Defaults to None (current).
            engine_types (list, optional): List of compatible engine types. Defaults to None.
            notes (str, optional): Additional notes about the model. Defaults to None.
        """
        self.id = id
        self.make = make
        self.model = model
        self.year_start = year_start
        self.year_end = year_end
        self.engine_types = engine_types or []
        self.notes = notes
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def get_year_range(self):
        """Get formatted year range string."""
        if self.year_end:
            return f"{self.year_start}-{self.year_end}"
        return f"{self.year_start}-Present"

    def get_full_name(self):
        """Get full vehicle name (make + model + year range)."""
        return f"{self.make} {self.model} ({self.get_year_range()})"

    def to_dict(self):
        """Convert car model to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "make": self.make,
            "model": self.model,
            "year_start": self.year_start,
            "year_end": self.year_end,
            "engine_types": self.engine_types,
            "notes": self.notes,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Create a CarModel instance from a dictionary."""
        car_model = cls(
            id=data.get("id"),
            make=data.get("make"),
            model=data.get("model"),
            year_start=data.get("year_start"),
            year_end=data.get("year_end"),
            engine_types=data.get("engine_types", []),
            notes=data.get("notes"),
        )
        return car_model
        
    def __str__(self):
        """Return string representation of the car model."""
        return self.get_full_name()