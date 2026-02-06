from datetime import datetime
import hashlib
import uuid


class User:
    """
    User model to represent registered customers.
    """

    def __init__(
        self,
        id=None,
        email=None,
        password=None,
        first_name=None,
        last_name=None,
        phone=None,
        addresses=None,
        is_active=True,
    ):
        """
        Initialize a new User.

        Args:
            id (int, optional): Unique identifier for the user. Defaults to None.
            email (str, optional): User email. Defaults to None.
            password (str, optional): User password (hashed). Defaults to None.
            first_name (str, optional): User first name. Defaults to None.
            last_name (str, optional): User last name. Defaults to None.
            phone (str, optional): User phone number. Defaults to None.
            addresses (list, optional): List of user addresses. Defaults to None.
            is_active (bool, optional): Whether the user account is active. Defaults to True.
        """
        self.id = id
        self.email = email
        self._password = password  # Hashed password
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone
        self.addresses = addresses or []
        self.is_active = is_active
        self.created_at = datetime.now()
        self.updated_at = datetime.now()

    def set_password(self, password):
        """Set the password by hashing it."""
        self._password = self._hash_password(password)

    def verify_password(self, password):
        """Verify that the given password matches the stored hash."""
        return self._password == self._hash_password(password)

    def _hash_password(self, password):
        """Hash a password using SHA-256."""
        # In a real application, use a more secure method like bcrypt
        return hashlib.sha256(password.encode()).hexdigest()

    def get_full_name(self):
        """Get the user's full name."""
        return (
            f"{self.first_name} {self.last_name}"
            if self.first_name and self.last_name
            else "User"
        )

    def add_address(self, address):
        """Add an address to the user's addresses."""
        address_id = str(uuid.uuid4())
        address["id"] = address_id
        self.addresses.append(address)
        self.updated_at = datetime.now()
        return address_id

    def update_address(self, address_id, new_address):
        """Update an existing address."""
        for i, addr in enumerate(self.addresses):
            if addr.get("id") == address_id:
                new_address["id"] = address_id
                self.addresses[i] = new_address
                self.updated_at = datetime.now()
                return True
        return False

    def remove_address(self, address_id):
        """Remove an address from the user's addresses."""
        for i, addr in enumerate(self.addresses):
            if addr.get("id") == address_id:
                del self.addresses[i]
                self.updated_at = datetime.now()
                return True
        return False

    def to_dict(self):
        """Convert user to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "phone": self.phone,
            "addresses": self.addresses,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
        }

    @classmethod
    def from_dict(cls, data):
        """Create a User instance from a dictionary."""
        user = cls(
            id=data.get("id"),
            email=data.get("email"),
            password=data.get("_password"),  # Note: should be hashed already
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            phone=data.get("phone"),
            addresses=data.get("addresses", []),
            is_active=data.get("is_active", True),
        )
        return user
