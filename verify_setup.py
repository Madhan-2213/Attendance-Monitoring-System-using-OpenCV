"""
Verification script to check if student login feature is properly set up
"""
from pymongo import MongoClient
import sys

def verify_setup():
    print("="*70)
    print("STUDENT LOGIN FEATURE - VERIFICATION CHECK")
    print("="*70)
    
    try:
        # Connect to MongoDB
        client = MongoClient('mongodb://localhost:27017/', serverSelectionTimeoutMS=5000)
        db = client['attendance_db']
        
        # Test connection
        client.server_info()
        print("\n✅ MongoDB Connection: OK")
        
        # Check users collection
        user_count = db.users.count_documents({})
        print(f"✅ Users Collection: {user_count} users found")
        
        # Check for admin users
        admin_count = db.users.count_documents({'role': 'admin'})
        print(f"   - Admin users: {admin_count}")
        
        # Check for student users
        student_count = db.users.count_documents({'role': 'student'})
        print(f"   - Student users: {student_count}")
        
        # List all users
        if user_count > 0:
            print("\n📋 User List:")
            users = db.users.find({})
            for i, user in enumerate(users, 1):
                role = user.get('role', 'unknown')
                email = user.get('email', user.get('username', 'N/A'))
                name = user.get('name', 'N/A')
                print(f"   {i}. {email} - Role: {role} - Name: {name}")
        
        # Check attendance_logs collection
        log_count = db.attendance_logs.count_documents({})
        print(f"\n✅ Attendance Logs: {log_count} records found")
        
        if log_count > 0:
            # Get unique students
            pipeline = [
                {"$group": {"_id": "$name", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}
            ]
            students_with_logs = list(db.attendance_logs.aggregate(pipeline))
            print(f"\n📊 Students with Attendance Records:")
            for student in students_with_logs[:10]:  # Show top 10
                print(f"   - {student['_id']}: {student['count']} records")
        
        # Check login_history collection
        login_count = db.login_history.count_documents({})
        print(f"\n✅ Login History: {login_count} records found")
        
        if login_count > 0:
            # Get unique students with logins
            pipeline = [
                {"$group": {"_id": "$email", "count": {"$sum": 1}}},
                {"$sort": {"count": -1}}
            ]
            students_with_logins = list(db.login_history.aggregate(pipeline))
            print(f"\n📊 Students with Login History:")
            for student in students_with_logins[:10]:  # Show top 10
                print(f"   - {student['_id']}: {student['count']} logins")
        
        # Check for test student
        test_student = db.users.find_one({'email': 'john.doe@student.com'})
        if test_student:
            print(f"\n✅ Test Student Account: Found")
            print(f"   - Email: john.doe@student.com")
            print(f"   - Name: {test_student.get('name', 'N/A')}")
            print(f"   - Register Number: {test_student.get('register_number', 'N/A')}")
            
            # Check test student's attendance
            test_logs = db.attendance_logs.count_documents({'name': test_student.get('name')})
            print(f"   - Attendance Records: {test_logs}")
            
            # Check test student's login history
            test_logins = db.login_history.count_documents({'email': test_student.get('email')})
            print(f"   - Login History Records: {test_logins}")
        else:
            print(f"\n⚠️  Test Student Account: Not found")
            print(f"   Run: python create_test_student.py")
        
        # Summary
        print("\n" + "="*70)
        print("SUMMARY")
        print("="*70)
        
        issues = []
        
        if user_count == 0:
            issues.append("No users found in database")
        
        if student_count == 0:
            issues.append("No student users found")
        
        if log_count == 0:
            issues.append("No attendance logs found")
        
        if issues:
            print("\n⚠️  ISSUES FOUND:")
            for issue in issues:
                print(f"   - {issue}")
            print("\n💡 Suggestions:")
            print("   - Run: python create_test_student.py")
            print("   - Or signup a new student at: http://localhost:5001/signup")
        else:
            print("\n✅ All checks passed!")
            print("\n🚀 Ready to test:")
            print("   1. Start app: python app.py")
            print("   2. Go to: http://localhost:5001/login")
            if test_student:
                print("   3. Login with: john.doe@student.com / password123")
            print("   4. View student dashboard with attendance data")
        
        print("="*70)
        
        client.close()
        return len(issues) == 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\n💡 Make sure:")
        print("   - MongoDB is running")
        print("   - Connection string is correct")
        return False

if __name__ == '__main__':
    success = verify_setup()
    sys.exit(0 if success else 1)
