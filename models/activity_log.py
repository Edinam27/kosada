from datetime import datetime


class ActivityLog:
    """
    ActivityLog model to track user and admin activities.
    """

    def __init__(
        self,
        id=None,
        user_email=None,
        activity_type=None,
        description=None,
        entity_type=None,
        entity_id=None,
        timestamp=None,
        ip_address=None,
        user_role=None,
    ):
        """
        Initialize a new ActivityLog.

        Args:
            id (int, optional): Unique identifier for the log entry. Defaults to None.
            user_email (str, optional): Email of the user performing the action. Defaults to None.
            activity_type (str, optional): Type of activity (e.g., 'CREATE', 'UPDATE', 'DELETE', 'LOGIN', 'PURCHASE'). Defaults to None.
            description (str, optional): Description of what was done. Defaults to None.
            entity_type (str, optional): Type of entity affected (e.g., 'PRODUCT', 'CATEGORY', 'ORDER', 'USER'). Defaults to None.
            entity_id (int, optional): ID of the affected entity. Defaults to None.
            timestamp (datetime, optional): When the action occurred. Defaults to None.
            ip_address (str, optional): IP address of the user. Defaults to None.
            user_role (str, optional): Role of the user (e.g., 'ADMIN', 'USER'). Defaults to None.
        """
        self.id = id
        self.user_email = user_email
        self.activity_type = activity_type
        self.description = description
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.timestamp = timestamp or datetime.now()
        self.ip_address = ip_address
        self.user_role = user_role

    @staticmethod
    def from_dict(data):
        """Create an ActivityLog instance from a dictionary."""
        return ActivityLog(
            id=data.get('id'),
            user_email=data.get('user_email'),
            activity_type=data.get('activity_type'),
            description=data.get('description'),
            entity_type=data.get('entity_type'),
            entity_id=data.get('entity_id'),
            timestamp=data.get('timestamp'),
            ip_address=data.get('ip_address'),
            user_role=data.get('user_role'),
        )

    def to_dict(self):
        """Convert ActivityLog instance to a dictionary."""
        return {
            'id': self.id,
            'user_email': self.user_email,
            'activity_type': self.activity_type,
            'description': self.description,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'timestamp': self.timestamp,
            'ip_address': self.ip_address,
            'user_role': self.user_role,
        }

    def __repr__(self):
        return f"ActivityLog({self.activity_type} - {self.user_email} - {self.description})"
