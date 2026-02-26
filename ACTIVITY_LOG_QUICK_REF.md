# Activity Logging System - Quick Reference Card

## ⚡ Quick Start

### View Activity Logs
1. Login to admin: `/admin/login`
2. Go to dashboard: `/admin`
3. Click **"Activity Logs"** card
4. Or visit: `/admin/activity-logs`

## 🔍 What Gets Logged Automatically

### Admin Actions
- ✅ Login/Logout
- ✅ Failed login attempts
- ✅ Create/Update/Delete Products
- ✅ Create/Update/Delete Categories
- ✅ Stock updates

### User Actions
- ✅ Register
- ✅ Login/Logout
- ✅ Failed login attempts

## 📊 Log Entry Contains

```
Timestamp     → When it happened
User Email    → Who did it
Role          → ADMIN or USER
Activity Type → LOGIN, CREATE, UPDATE, DELETE, etc.
Description   → What was done (detailed)
Entity Type   → PRODUCT, CATEGORY, USER, ORDER, etc.
Entity ID     → Which specific item (if applicable)
IP Address    → Where request came from
```

## 🎨 Color Badges

| Badge | Meaning |
|-------|---------|
| 🟩 Green | CREATE - New item added |
| 🟦 Blue | UPDATE - Item modified |
| 🟥 Red | DELETE - Item removed / LOGIN_FAILED |
| 🟦 Cyan | LOGIN - User logged in |
| ⬜ Gray | LOGOUT - User logged out |
| 🟧 Orange | PURCHASE - Order placed |

## 💻 Code Integration

### Already Integrated In:
- Admin Login/Logout ✅
- Product Management ✅
- Category Management ✅
- Inventory Updates ✅
- User Registration/Login ✅

### To Add Logging Elsewhere:
```python
db.log_activity(
    user_email=session.get("admin_email", "unknown"),
    activity_type="YOUR_ACTION",  # LOGIN, CREATE, UPDATE, DELETE, etc.
    description="What happened here",
    entity_type="PRODUCT",  # What entity was affected
    entity_id=42,  # ID of that entity
    ip_address=get_client_ip(),  # Already imported
    user_role="ADMIN"  # ADMIN or USER
)
```

## 📋 Database Query Examples

```python
# Get all logs
all_logs = db.get_activity_logs()

# Get specific user's activities
user_logs = db.get_activity_logs(user_email="admin@noracarparts.com")

# Get specific activity type
login_logs = db.get_activity_logs(activity_type="LOGIN")

# Get combined filter
specific = db.get_activity_logs(
    user_email="admin@noracarparts.com",
    activity_type="CREATE"
)

# Get count
total_count = db.get_activity_logs_count()

# Get recent only
recent = db.get_recent_activity_logs(limit=50)

# Paginated (50 per page)
page1 = db.get_activity_logs(limit=50, offset=0)
page2 = db.get_activity_logs(limit=50, offset=50)
```

## 🛠️ Database Table

```sql
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,              -- Auto-generated
    user_email VARCHAR(255),            -- Who
    activity_type VARCHAR(50),          -- What type (LOGIN, CREATE, etc)
    description TEXT,                   -- Details
    entity_type VARCHAR(50),            -- What entity (PRODUCT, CATEGORY)
    entity_id INTEGER,                  -- Which one
    timestamp TIMESTAMP,                -- When (auto-set)
    ip_address VARCHAR(45),             -- Where from
    user_role VARCHAR(50)               -- ADMIN or USER
);
```

## 🔐 Security Features

- **IP Tracking**: Every action shows source IP
- **Role Tracking**: Know if ADMIN or USER did it
- **Failed Login Tracking**: See all failed attempts
- **Audit Trail**: Complete history of changes

## 📱 UI Features

- **Responsive**: Works on desktop & mobile
- **Paginated**: 50 items per page
- **Sortable**: Click headers to sort (when enhanced)
- **Filterable**: Filter by user/type (when enhanced)
- **Statistics**: Shows total activities & pages
- **Color-Coded**: Visual activity type indicators
- **Time-Stamped**: ISO format dates

## 🚀 Performance Tips

- **Pagination**: Always paginate for large datasets
- **Filtering**: Use filters when possible to narrow results
- **Indexes** (recommended):
  ```sql
  CREATE INDEX idx_activity_timestamp ON activity_logs(timestamp);
  CREATE INDEX idx_activity_user_email ON activity_logs(user_email);
  CREATE INDEX idx_activity_type ON activity_logs(activity_type);
  ```

## 📝 Log Entry Example

```
Timestamp:    2024-02-26 14:30:45
User Email:   admin@noracarparts.com
Role:         ADMIN
Activity:     CREATE
Description:  Created product 'Brake Pads' with price $150.00
Entity:       PRODUCT #42
IP Address:   192.168.1.100
```

## 🔗 Important Routes

| Route | Purpose |
|-------|---------|
| `/admin/login` | Admin login |
| `/admin` | Dashboard with quick links |
| `/admin/activity-logs` | View all activity logs |
| `/admin/products/add` | Add product (logs CREATE) |
| `/admin/products/edit/<id>` | Edit product (logs UPDATE) |
| `/admin/products/delete/<id>` | Delete product (logs DELETE) |

## ⚙️ Configuration

### Items Per Page
In `app.py`, `admin_activity_logs()`:
```python
items_per_page = 50  # Change this value
```

### Filter Capabilities
Already ready to use:
- Filter by user email
- Filter by activity type
- Combine both filters

## 🧪 Quick Test

1. Go to `/admin/login`
2. Login with: `admin@noracarparts.com` / `admin123`
3. Create a product in `/admin/products/add`
4. View logs in `/admin/activity-logs`
5. Should see your CREATE action with full details

## 📞 Support

See full documentation:
- `ACTIVITY_LOGGING.md` - Technical details
- `ACTIVITY_LOGS_SETUP.md` - Setup guide
- `IMPLEMENTATION_SUMMARY.md` - Complete overview

## ✨ Ready to Use!

The system is **fully integrated and functional**. 
No additional configuration needed.

Start tracking activities immediately! 🎉
