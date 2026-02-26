# Activity Logging System - Quick Start Guide

## What Was Created

A complete, functional **Activity Logging System** for tracking all user and admin actions in your Nora Car Parts application.

## Key Components

### 1. **Activity Log Model** (`models/activity_log.py`)
- Represents individual activity log entries
- Methods: `from_dict()`, `to_dict()`, `__repr__()`
- Stores complete activity information

### 2. **Database Layer** (Enhanced `database.py`)
- **New Table**: `activity_logs` - Stores all activities
- **New Methods**:
  - `log_activity()` - Create new activity log
  - `get_activity_logs()` - Retrieve logs with filtering
  - `get_activity_logs_count()` - Get total count
  - `get_recent_activity_logs()` - Get recent entries

### 3. **Admin Dashboard** (Enhanced `app.py`)
- **New Route**: `/admin/activity-logs` - View all activities
- **Automated Logging** for:
  - Admin login/logout
  - Admin failed login attempts
  - User registration/login/logout
  - User failed login attempts
  - Product creation/update/delete
  - Category creation/update/delete
  - Inventory updates

### 4. **Activity Logs Page** (`templates/admin/activity_logs.html`)
- Beautiful, responsive UI
- Pagination (50 items per page)
- Color-coded activity badges
- Shows: timestamp, user, role, action type, description, entity, IP
- Statistics: total activities, page info
- Mobile-friendly design

## What Gets Logged

```
✅ ADMIN ACTIONS:
   - Admin login/logout
   - Failed admin logins
   - Product creation/updates/deletion
   - Category creation/updates/deletion
   - Inventory updates

✅ USER ACTIONS:
   - User registration
   - User login/logout  
   - Failed user logins

✅ ADDITIONAL INFO:
   - Exact timestamp
   - User email
   - User role (ADMIN/USER)
   - IP address (for security tracking)
   - Entity type and ID affected
   - Detailed description of action
```

## Accessing Activity Logs

1. **Login to Admin Dashboard**: `/admin/login`
2. **Go to Dashboard**: `/admin`
3. **Click "Activity Logs"** card or visit `/admin/activity-logs`
4. **View paginated list** of all activities with full details

## Database Schema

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

## Example Activities Logged

```
[LOGIN] admin@noracarparts.com logged in (IP: 192.168.1.1)
[CREATE] Created product 'Brake Pads' (ID: 42) - Price: $150.00
[UPDATE] Updated product 'Engine Oil' (ID: 15) - Price: $220.00, Quantity: 28
[DELETE] Deleted product 'Headlight Bulbs' (ID: 5)
[LOGIN] user@example.com registered and logged in
[LOGOUT] admin@noracarparts.com logged out
```

## Features

- ✅ **Real-time Logging** - Activities logged immediately
- ✅ **Pagination** - 50 items per page
- ✅ **Filtering** - By user email and activity type (ready to use)
- ✅ **Security** - IP address and role tracking
- ✅ **Responsive** - Works on all devices
- ✅ **Color-coded** - Visual badges for quick scanning
- ✅ **Detailed** - Complete description of every action
- ✅ **Statistics** - Shows total count and page information

## Usage in Code

```python
# Log an activity
db.log_activity(
    user_email="admin@noracarparts.com",
    activity_type="CREATE",
    description="Created product 'New Item'",
    entity_type="PRODUCT",
    entity_id=99,
    ip_address="192.168.1.1",
    user_role="ADMIN"
)

# Get recent logs
logs = db.get_recent_activity_logs(limit=50)

# Get logs with filters
admin_logins = db.get_activity_logs(
    activity_type="LOGIN",
    user_email="admin@noracarparts.com"
)

# Get count
total = db.get_activity_logs_count()
```

## Next Steps (Optional Enhancements)

1. **Advanced Filtering UI**
   - Date range picker
   - Activity type dropdown
   - User email search box

2. **Export Functionality**
   - Download as CSV
   - Download as PDF report

3. **Alerts & Notifications**
   - Email alerts for suspicious activities
   - Multiple failed login attempts
   - Bulk deletions

4. **Analytics**
   - Activity trends
   - User behavior analysis
   - Peak activity times

## Testing the System

1. **Admin Actions**:
   ```
   1. Go to /admin/login
   2. Login with admin@noracarparts.com / admin123
   3. Go to /admin/products and create/edit/delete a product
   4. Click "Activity Logs" - you should see your actions listed
   ```

2. **User Actions**:
   ```
   1. Go to /register
   2. Register with a new email
   3. Logout
   4. Go back to /admin/activity-logs
   5. Search for your user email - see all activities
   ```

## Files Modified/Created

### Created:
- ✅ `models/activity_log.py` - Activity model
- ✅ `templates/admin/activity_logs.html` - Admin dashboard page
- ✅ `ACTIVITY_LOGGING.md` - Detailed documentation

### Modified:
- ✅ `database.py` - Added table and methods
- ✅ `app.py` - Added logging calls
- ✅ `templates/admin/dashboard.html` - Added link to activity logs

## Support

For help setting up indexing or other database optimizations, see `ACTIVITY_LOGGING.md`.

---

**Your activity logging system is now fully functional and ready to use!** 🎉
