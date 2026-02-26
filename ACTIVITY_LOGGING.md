# Activity Logging System - Implementation Guide

## Overview
A comprehensive real-time activity logging system has been implemented for the Nora Car Parts admin dashboard. This system tracks all user and admin activities including logins, product modifications, category management, and more.

## Features

### 1. **Activity Types Tracked**
   - **REGISTER**: User account registration
   - **LOGIN**: User/Admin successful login
   - **LOGOUT**: User/Admin logout
   - **LOGIN_FAILED**: Failed login attempts
   - **CREATE**: Product or category creation
   - **UPDATE**: Product or category updates
   - **DELETE**: Product or category deletion
   - **PURCHASE**: Customer orders (ready to implement)

### 2. **Logged Information**
   Each activity log entry includes:
   - **Timestamp**: When the action occurred
   - **User Email**: Who performed the action
   - **Activity Type**: What type of action was performed
   - **Description**: Detailed description of what happened
   - **Entity Type**: Type of entity affected (PRODUCT, CATEGORY, USER, ADMIN, ORDER)
   - **Entity ID**: ID of the affected entity
   - **IP Address**: Client's IP address for security tracking
   - **User Role**: Role of the user (ADMIN or USER)

## Database

### Activity Logs Table
The system uses a PostgreSQL table called `activity_logs`:

```sql
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_email VARCHAR(255),
    activity_type VARCHAR(50) NOT NULL,
    description TEXT,
    entity_type VARCHAR(50),
    entity_id INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    user_role VARCHAR(50)
);
```

## Implementation Details

### 1. **New Files Created**
   - `models/activity_log.py`: ActivityLog model class for handling activity data
   - `templates/admin/activity_logs.html`: Admin dashboard page to view activity logs

### 2. **Modified Files**
   - `database.py`: Added ActivityLog import and database methods
   - `app.py`: Added activity logging calls to relevant routes

### 3. **Database Methods Added** (in `DatabaseManager` class)

#### `log_activity()`
Logs a new activity to the database.
```python
db.log_activity(
    user_email="admin@noracarparts.com",
    activity_type="CREATE",
    description="Created product 'Brake Pads'",
    entity_type="PRODUCT",
    entity_id=42,
    ip_address="192.168.1.1",
    user_role="ADMIN"
)
```

#### `get_activity_logs(limit, offset, user_email, activity_type)`
Retrieves activity logs with optional filtering.
```python
logs = db.get_activity_logs(limit=50, offset=0)
logs = db.get_activity_logs(user_email="user@example.com", activity_type="LOGIN")
```

#### `get_activity_logs_count(user_email, activity_type)`
Gets the total count of activity logs.
```python
total = db.get_activity_logs_count()
```

#### `get_recent_activity_logs(limit)`
Gets the most recent activity logs.
```python
recent_logs = db.get_recent_activity_logs(limit=50)
```

## Admin Dashboard Integration

### Activity Logs Page
**Route**: `/admin/activity-logs`
**Accessible**: Only to authenticated admins

Features:
- **Pagination**: View logs 50 per page with navigation controls
- **Statistics**: Display total activities, current page, and total pages
- **Visual Badges**: Color-coded activity types (CREATE, UPDATE, DELETE, LOGIN, etc.)
- **Search & Filter**: Ready to filter by user email and activity type
- **Responsive Design**: Works on desktop and mobile devices

### Dashboard Link
A new "Activity Logs" card has been added to the admin dashboard (`/admin`) with a quick link to access the logs page.

## Tracked Activities by Feature

### Authentication
- Admin login/logout
- Admin login failures
- User registration
- User login/logout
- User login failures

### Product Management
- Product creation
- Product updates (price, quantity, description, etc.)
- Product deletion

### Category Management
- Category creation
- Category updates
- Category deletion

### Inventory Management
- Stock updates (single and bulk)

## Security Features

### IP Address Tracking
Every activity is logged with the client's IP address for:
- Security monitoring
- Fraud detection
- Access pattern analysis

### User Role Tracking
Activities are tagged with the user's role (ADMIN or USER) for:
- Admin action auditing
- User activity monitoring
- Role-based access reviewing

## Usage Examples

### View Admin Login Activity
```python
logs = db.get_activity_logs(
    activity_type="LOGIN",
    user_email="admin@noracarparts.com"
)
```

### View All Activities for a User
```python
logs = db.get_activity_logs(user_email="user@example.com")
```

### Get Recent Product Changes
```python
logs = db.get_activity_logs(activity_type="DELETE", limit=100)
```

## Future Enhancements

1. **Filtering UI**: Add filters on the admin page for:
   - Date range filtering
   - Activity type filtering
   - User email searching
   - IP address filtering

2. **Export Functionality**: Download activity logs as CSV/PDF

3. **Alerts**: Email admin on suspicious activities
   - Multiple failed logins
   - Bulk product deletions
   - Price changes

4. **Advanced Analytics**: 
   - Activity heatmaps by time
   - User activity trends
   - Performance metrics

5. **Audit Reports**: 
   - Monthly activity summaries
   - User action reconciliation
   - System usage statistics

## Template Features

### Activity Log Table
Displays:
- **Timestamp**: When action occurred
- **User Email**: Who did it
- **Role**: User type
- **Activity Type**: CREATE, UPDATE, DELETE, LOGIN, etc. (with color badges)
- **Description**: Detailed description of action
- **Entity**: Type of entity affected
- **IP Address**: Source IP address

### Badges
Activity types are color-coded:
- 🟩 **CREATE** - Green (new items added)
- 🟦 **UPDATE** - Blue (modifications)
- 🟥 **DELETE** - Red (removals)
- 🟨 **LOGIN** - Cyan (access)
- **LOGOUT** - Gray (disconnections)
- **LOGIN_FAILED** - Red (security)
- **PURCHASE** - Orange (transactions)

## Performance Considerations

1. **Database Indexing**: Consider adding indexes on:
   ```sql
   CREATE INDEX idx_activity_timestamp ON activity_logs(timestamp);
   CREATE INDEX idx_activity_user_email ON activity_logs(user_email);
   CREATE INDEX idx_activity_type ON activity_logs(activity_type);
   ```

2. **Retention Policy**: Implement log rotation after X days
   ```python
   # Delete logs older than 90 days
   cur.execute("DELETE FROM activity_logs WHERE timestamp < NOW() - INTERVAL '90 days'")
   ```

3. **Query Optimization**: Use LIMIT and OFFSET for pagination (already implemented)

## Testing

To test the activity logging system:

1. **Admin Actions**:
   - Login to admin dashboard
   - Create/update/delete products
   - Check activity logs page
   - Verify entries appear immediately

2. **User Actions**:
   - Register a new user account
   - Login/logout as user
   - Check admin activity logs for user activities

3. **Security Testing**:
   - Attempt failed logins
   - Verify IP addresses are captured
   - Check role assignment accuracy

## API Contract

### Activity Log Object
```python
{
    'id': int,
    'user_email': str,
    'activity_type': str,
    'description': str,
    'entity_type': str,
    'entity_id': int,
    'timestamp': datetime,
    'ip_address': str,
    'user_role': str
}
```

## Conclusion

The activity logging system provides comprehensive audit trails for all important actions in the Nora Car Parts admin system. This enables:
- **Accountability**: Track who did what and when
- **Security**: Monitor unauthorized access attempts
- **Compliance**: Meet audit requirements
- **Troubleshooting**: Debug issues by reviewing activity history
