# Student Login & Attendance Viewing Feature

## Overview
Students can now log in with their email and view their attendance details including:
- Total attendance days
- Attendance rate (last 30 days)
- Weekly and daily attendance
- Visual attendance pattern chart
- Detailed attendance history

## Implementation Details

### 1. User Model Updates ([models.py](models.py))
- Added `role` field: `'admin'` or `'student'`
- Added `email` field for login
- Added `name` and `register_number` fields for student accounts
- Created `get_by_email()` method for email-based authentication

### 2. Authentication Updates ([routes/auth.py](routes/auth.py))
- Updated login route to support email authentication
- Role-based redirect:
  - **Students** → `/student/dashboard`
  - **Admins** → `/dashboard`
- Updated signup to create student accounts with `role='student'`
- New route: `/student/dashboard` - Student-specific dashboard

### 3. Student Dashboard Template ([templates/student_dashboard.html](templates/student_dashboard.html))
Features:
- 📊 Statistics cards showing attendance metrics
- 📈 Interactive chart showing 30-day attendance pattern
- 📋 Recent attendance history table (last 50 records)
- 🎨 Modern, responsive design with gradient background

## Usage

### For Students:
1. **Sign Up**: Go to `/signup`
   - Enter name, register number, email, and password
   - Complete face capture (10 photos required)
   - Account is created with `role='student'`

2. **Login**: Go to `/login`
   - Enter email and password
   - Redirected to student dashboard

3. **View Attendance**: Student dashboard shows:
   - Total days present
   - Attendance percentage
   - Weekly/daily attendance
   - Visual chart of attendance pattern
   - Recent attendance history

### For Admins:
- Existing admin accounts can still login
- Admins are redirected to the main dashboard
- Admins can manage students, view all attendance, etc.

## Database Migration

Run this script to update existing users with the new role field:

```bash
python update_users.py
```

This will:
- Add `role='admin'` to all existing users
- Add `email` field (uses username as email)
- Add `name` and `register_number` fields

## API Endpoints

### Student Routes
- `GET /login` - Login page
- `POST /login` - Authenticate user
- `GET /signup` - Student registration page
- `POST /signup` - Create student account
- `GET /student/dashboard` - Student dashboard (requires login)
- `GET /logout` - Logout

### Data Flow
1. Student signs up → Creates user account + face embedding
2. Student logs in → Checks credentials
3. System checks role → Redirects to appropriate dashboard
4. Student dashboard → Fetches attendance logs from MongoDB
5. Display statistics and charts

## Security Features
- Password hashing with bcrypt
- Flask-Login session management
- `@login_required` decorator for protected routes
- Role-based access control

## Technical Stack
- **Backend**: Flask, Flask-Login, Flask-Bcrypt
- **Database**: MongoDB (attendance_logs collection)
- **Frontend**: Bootstrap 5, Chart.js
- **Face Recognition**: Custom detector with embeddings

## Database Schema

### Users Collection
```javascript
{
  _id: ObjectId,
  email: String,          // Login email
  username: String,       // Backward compatibility
  password_hash: String,
  role: String,          // 'admin' or 'student'
  name: String,          // Student's full name
  register_number: String,
  created_at: DateTime
}
```

### Attendance Logs Collection
```javascript
{
  _id: ObjectId,
  name: String,          // Student name (may have suffix like _Far, _Robust)
  timestamp: DateTime,   // When attendance was marked
  status: String,        // 'present'
  manual: Boolean        // If manually marked
}
```

## Future Enhancements
- Export attendance to PDF/CSV
- Email notifications for low attendance
- Biometric attendance marking from student dashboard
- Parent portal integration
- Mobile app support
