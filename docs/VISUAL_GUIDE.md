<!-- # Student Login Feature - Visual Flow

## 🔄 User Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                    SMART ATTENDANCE SYSTEM                   │
│                      Login Page (/login)                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
                  User enters Email & Password
                           │
                           ▼
        ┌──────────────────────────────────────┐
        │    Authentication Check (auth.py)     │
        │   • Check email in database           │
        │   • Verify password hash              │
        │   • Check user role                   │
        └──────────────┬───────────────────────┘
                       │
         ┌─────────────┴─────────────┐
         │                           │
    role='admin'                role='student'
         │                           │
         ▼                           ▼
┌────────────────────┐      ┌────────────────────┐
│  Admin Dashboard   │      │ Student Dashboard  │
│  (/dashboard)      │      │ (/student/dashboard)│
├────────────────────┤      ├────────────────────┤
│ • View all students│      │ • View own stats   │
│ • Manage attendance│      │ • Attendance chart │
│ • Add/delete users │      │ • History table    │
│ • Export reports   │      │ • Personal metrics │
└────────────────────┘      └────────────────────┘
```

## 📊 Student Dashboard Layout

```
┌───────────────────────────────────────────────────────────────────┐
│  🎓 Smart Attendance              👤 John Doe        🚪 Logout    │
├───────────────────────────────────────────────────────────────────┤
│                                                                   │
│  👋 Welcome back, John Doe!                                       │
│  Register Number: STU2024001                                      │
│  🕐 Last Seen: 2026-01-03 09:30:00                               │
│                                                                   │
├─────────────┬──────────────┬──────────────┬───────────────────────┤
│  ✅ Total   │  📊 Rate     │  📅 Week     │  📆 Today            │
│     23      │    77%       │     5        │      1               │
│  Days       │  30 Days     │  Days        │  Records             │
└─────────────┴──────────────┴──────────────┴───────────────────────┘
│                                                                   │
│  📈 Attendance Pattern (Last 30 Days)                            │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                                                           │  │
│  │      ██     ██  ██     ██  ██     ██                      │  │
│  │   ██ ██  ██ ██████  ██ ████ ██ ████ ██                   │  │
│  │ ██████████████████████████████████████                   │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                   │
├───────────────────────────────────────────────────────────────────┤
│  📋 Recent Attendance History                                     │
│  ┌─────┬────────────┬──────────┬──────────┐                     │
│  │  #  │    Date    │   Time   │  Status  │                     │
│  ├─────┼────────────┼──────────┼──────────┤                     │
│  │  1  │ 2026-01-03 │ 09:30:00 │ ✅ Present│                    │
│  │  2  │ 2026-01-02 │ 08:45:00 │ ✅ Present│                    │
│  │  3  │ 2025-12-31 │ 09:15:00 │ ✅ Present│                    │
│  │  4  │ 2025-12-30 │ 08:30:00 │ ✅ Present│                    │
│  │ ... │    ...     │   ...    │   ...    │                     │
│  └─────┴────────────┴──────────┴──────────┘                     │
└───────────────────────────────────────────────────────────────────┘
```

## 🗂️ Database Structure

```
MongoDB: attendance_db
│
├── Collection: users
│   ├── Document (Admin)
│   │   ├── _id: ObjectId(...)
│   │   ├── email: "madhan@admin.com"
│   │   ├── password_hash: "..."
│   │   ├── role: "admin"
│   │   ├── name: "madhan"
│   │   └── register_number: ""
│   │
│   └── Document (Student)
│       ├── _id: ObjectId(...)
│       ├── email: "john.doe@student.com"
│       ├── password_hash: "..."
│       ├── role: "student"
│       ├── name: "John Doe"
│       └── register_number: "STU2024001"
│
└── Collection: attendance_logs
    ├── Document
    │   ├── _id: ObjectId(...)
    │   ├── name: "John Doe"
    │   ├── timestamp: ISODate("2026-01-03T09:30:00Z")
    │   ├── status: "present"
    │   └── manual: false
    │
    └── ... (more attendance records)
```

## 🔑 Key Components

### 1. Models ([models.py](models.py))
```python
class User:
    - id
    - email          # Login credential
    - password_hash  # Hashed password
    - role           # 'admin' or 'student'
    - name           # Full name
    - register_number # Student ID
```

### 2. Routes ([routes/auth.py](routes/auth.py))
```python
/login          → Login page & authentication
/signup         → Student registration
/logout         → Logout
/student/dashboard → Student dashboard (protected)
```

### 3. Templates
```
login.html           → Login form
signup.html          → Registration with face capture
student_dashboard.html → Student attendance view
```

## 📱 Features Overview

| Feature | Description | Status |
|---------|-------------|--------|
| Role-based Auth | Admin vs Student | ✅ |
| Student Signup | With face capture | ✅ |
| Email Login | Secure authentication | ✅ |
| Attendance Stats | Total, rate, weekly | ✅ |
| Visual Chart | 30-day pattern | ✅ |
| History Table | Last 50 records | ✅ |
| Responsive UI | Mobile-friendly | ✅ |

## 🧪 Test Credentials

### Admin Account
```
Email: madhan@admin.com
Role: admin
Access: Full system management
```

### Student Account (Test)
```
Email: john.doe@student.com
Password: password123
Role: student
Access: Personal attendance only
```

## 🚀 Quick Test Steps

1. **Start the server**
   ```bash
   python app.py
   ```

2. **Access login page**
   ```
   http://localhost:5001/login
   ```

3. **Test as Student**
   - Email: `john.doe@student.com`
   - Password: `password123`
   - ➡️ Redirected to Student Dashboard

4. **Test as Admin**
   - Email: `madhan@admin.com`
   - Password: (your admin password)
   - ➡️ Redirected to Admin Dashboard

## 📊 Sample Data

The test student has:
- ✅ 23 attendance records (out of 30 days)
- 📈 ~77% attendance rate
- 📅 Random attendance pattern over last 30 days
- 🕐 Times between 8 AM - 10 AM

## 🎯 User Experience

**Student logs in:**
1. Sees welcome message with their name
2. Views attendance statistics at a glance
3. Checks attendance chart for patterns
4. Reviews detailed history in table
5. Logs out when done

**Admin logs in:**
1. Sees full dashboard
2. Can manage all students
3. Access all system features
4. View all attendance records

---

**Everything is ready to use! 🎉** -->
