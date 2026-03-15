# Student Login History Feature 🔐

## Overview
The system now tracks and displays student login history, providing transparency and security monitoring.

## What's Tracked

When a student logs in, the system automatically records:
- ✅ **Email** - Student's login email
- ✅ **Name** - Student's full name
- ✅ **Register Number** - Student ID
- ✅ **Login Time** - Exact date and time of login
- ✅ **IP Address** - Device IP address
- ✅ **User Agent** - Browser and device information

## Features

### 1. Automatic Login Tracking
Every time a student logs in:
```python
# Automatically executed during login
login_history.insert({
    'email': 'john.doe@student.com',
    'name': 'John Doe',
    'register_number': 'STU2024001',
    'login_time': '2026-01-03 09:30:00',
    'ip_address': '192.168.1.100',
    'user_agent': 'Mozilla/5.0...'
})
```

### 2. Login History Display
Students can view their login history on the dashboard:
- **Last 20 logins** displayed in a table
- **Total login count** badge
- Date, time, IP address, and device info
- Sorted by most recent first

### 3. Security Benefits
- 🔒 Detect unauthorized access
- 👀 Monitor login patterns
- 📱 Identify devices used
- 🌍 Track login locations (by IP)

## Student Dashboard View

```
┌─────────────────────────────────────────────────────────────┐
│  📋 Login History         [15 Total Logins]                 │
├────┬──────────────────┬──────────────┬──────────────────────┤
│ #  │ Login Date/Time  │ IP Address   │ Device/Browser       │
├────┼──────────────────┼──────────────┼──────────────────────┤
│ 1  │ 2026-01-03       │ 192.168.1.100│ Mozilla/5.0 (Mac...  │
│    │ 09:30:00         │              │                      │
├────┼──────────────────┼──────────────┼──────────────────────┤
│ 2  │ 2026-01-02       │ 192.168.1.101│ Mozilla/5.0 (Win...  │
│    │ 08:45:00         │              │                      │
├────┼──────────────────┼──────────────┼──────────────────────┤
│ 3  │ 2026-01-01       │ 10.0.0.50    │ Mozilla/5.0 (iPh...  │
│    │ 10:15:00         │              │                      │
└────┴──────────────────┴──────────────┴──────────────────────┘
```

## Database Schema

### Collection: `login_history`

```javascript
{
  _id: ObjectId("..."),
  email: "john.doe@student.com",
  name: "John Doe",
  register_number: "STU2024001",
  login_time: ISODate("2026-01-03T09:30:00Z"),
  ip_address: "192.168.1.100",
  user_agent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)..."
}
```

### Indexes
For better performance, create indexes on:
```javascript
db.login_history.createIndex({ "email": 1, "login_time": -1 })
db.login_history.createIndex({ "login_time": -1 })
```

## Implementation Details

### 1. Login Route ([routes/auth.py](routes/auth.py))

```python
@auth.route('/login', methods=['GET', 'POST'])
def login():
    # ... authentication logic ...
    
    # Track login history for students
    if user.role == 'student':
        mongo.db.login_history.insert_one({
            'email': user.email,
            'name': user.name,
            'register_number': user.register_number,
            'login_time': datetime.now(),
            'ip_address': request.remote_addr,
            'user_agent': request.user_agent.string
        })
```

### 2. Student Dashboard Route

```python
@auth.route('/student/dashboard')
@login_required
def student_dashboard():
    # ... other logic ...
    
    # Get login history (last 20)
    login_history = list(mongo.db.login_history.find(
        {'email': current_user.email}
    ).sort('login_time', -1).limit(20))
    
    # Total login count
    total_logins = mongo.db.login_history.count_documents(
        {'email': current_user.email}
    )
```

### 3. Template ([templates/student_dashboard.html](templates/student_dashboard.html))

Displays login history in a responsive table with:
- Sequential numbering
- Formatted dates and times
- Color-coded IP addresses
- Truncated user agent strings

## Usage Examples

### For Students

1. **Login to account**
   - Go to: `http://localhost:5001/login`
   - Enter email and password
   - Login is automatically recorded

2. **View login history**
   - Scroll down on dashboard
   - See "Login History" section
   - Review recent logins
   - Check for suspicious activity

### For Administrators

Query login history in MongoDB:

```javascript
// Get all logins for a student
db.login_history.find({ email: "john.doe@student.com" })

// Count total logins
db.login_history.count({ email: "john.doe@student.com" })

// Get logins from last 7 days
db.login_history.find({
  email: "john.doe@student.com",
  login_time: { $gte: new Date(Date.now() - 7*24*60*60*1000) }
})

// Get unique IP addresses used
db.login_history.distinct("ip_address", { 
  email: "john.doe@student.com" 
})
```

## Security Use Cases

### 1. Unauthorized Access Detection
Student notices unfamiliar IP address or device:
```
Alert: Login from unknown device
IP: 203.45.67.89 (Previously: 192.168.1.100)
Action: Change password immediately
```

### 2. Account Sharing Detection
Multiple simultaneous logins from different IPs:
```
Warning: Concurrent logins detected
IP1: 192.168.1.100 at 09:00 AM
IP2: 10.0.0.50 at 09:05 AM
Action: Investigate potential account sharing
```

### 3. Login Pattern Analysis
Unusual login times or frequencies:
```
Pattern: Regular logins 8-10 AM weekdays
Anomaly: Login at 2 AM on Sunday
Action: Flag for review
```

## Privacy Considerations

- ✅ Only students can see their own login history
- ✅ Admin access requires proper authorization
- ✅ IP addresses are stored but not publicly displayed
- ✅ User agents truncated to prevent excessive data

## Test Data

Test student account includes:
- **15 sample login records**
- Various IP addresses (simulated)
- Different user agents (Desktop/Mobile)
- Random times over past 15 days

## Future Enhancements

Potential additions:
- 🔔 Email alerts for new logins
- 🌍 IP geolocation (city/country)
- 📊 Login analytics dashboard
- 🔐 Two-factor authentication
- 📱 Device fingerprinting
- ⏰ Session duration tracking
- 🚫 Login attempt failures log

## Benefits

### For Students
- Monitor account security
- Verify own access patterns
- Detect unauthorized logins
- Peace of mind

### For Administrators
- Audit trail for compliance
- Security monitoring
- Usage analytics
- Troubleshooting support

## Related Files

- `routes/auth.py` - Login tracking logic
- `templates/student_dashboard.html` - Display UI
- `create_test_student.py` - Sample data generator
- `verify_setup.py` - Verification script

---

**Your account security matters! 🔒**

Students can now monitor their login activity and ensure their account is secure.
