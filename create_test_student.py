"""
Test script to create a sample student account for testing the student dashboard
This creates a student user account (without face registration for quick testing)
"""
from pymongo import MongoClient
from flask_bcrypt import Bcrypt
from datetime import datetime, timedelta
import random

bcrypt = Bcrypt()

def create_test_student():
    # Connect to MongoDB
    client = MongoClient('mongodb://localhost:27017/')
    db = client['attendance_db']
    
    # Test student details
    email = "john.doe@student.com"
    password = "password123"
    name = "John Doe"
    register_number = "STU2024001"
    
    # Check if student already exists
    existing = db.users.find_one({'email': email})
    if existing:
        print(f"Student {email} already exists!")
        student_id = existing['_id']
    else:
        # Create student account
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        
        result = db.users.insert_one({
            'email': email,
            'username': email,
            'password_hash': hashed_pw,
            'role': 'student',
            'name': name,
            'register_number': register_number,
            'created_at': datetime.now()
        })
        student_id = result.inserted_id
        print(f"✓ Created student account: {email}")
        print(f"  Password: {password}")
        print(f"  Name: {name}")
        print(f"  Register Number: {register_number}")
    
    # Create sample attendance logs for the past 30 days
    print(f"\n✓ Creating sample attendance logs...")
    
    # Delete existing logs for this student
    db.attendance_logs.delete_many({'name': name})
    
    # Create attendance for random days in the past 30 days (simulate 70% attendance)
    for i in range(30):
        date = datetime.now() - timedelta(days=i)
        # 70% chance of being present
        if random.random() < 0.7:
            # Random time between 8 AM and 10 AM
            hour = random.randint(8, 10)
            minute = random.randint(0, 59)
            timestamp = date.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            db.attendance_logs.insert_one({
                'name': name,
                'timestamp': timestamp,
                'status': 'present',
                'manual': False
            })
    
    # Count created logs
    log_count = db.attendance_logs.count_documents({'name': name})
    print(f"✓ Created {log_count} attendance log entries")
    
    # Create sample login history
    print(f"\n✓ Creating sample login history...")
    
    # Delete existing login history for this student
    db.login_history.delete_many({'email': email})
    
    # Create login history for the past 15 days
    for i in range(15):
        date = datetime.now() - timedelta(days=i)
        # Random time between 7 AM and 11 AM
        hour = random.randint(7, 11)
        minute = random.randint(0, 59)
        login_time = date.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # Random IP addresses (simulated)
        ip_addresses = ['192.168.1.100', '192.168.1.101', '10.0.0.50', '172.16.0.10']
        
        # Random user agents
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) Safari/604.1',
            'Mozilla/5.0 (Linux; Android 13) Chrome/120.0.0.0 Mobile'
        ]
        
        db.login_history.insert_one({
            'email': email,
            'name': name,
            'register_number': register_number,
            'login_time': login_time,
            'ip_address': random.choice(ip_addresses),
            'user_agent': random.choice(user_agents)
        })
    
    # Count created login history
    login_count = db.login_history.count_documents({'email': email})
    print(f"✓ Created {login_count} login history entries")
    
    print("\n" + "="*60)
    print("TEST STUDENT ACCOUNT CREATED SUCCESSFULLY!")
    print("="*60)
    print(f"\nLogin Credentials:")
    print(f"  Email: {email}")
    print(f"  Password: {password}")
    print(f"\nTo test:")
    print(f"  1. Start the Flask app: python app.py")
    print(f"  2. Go to: http://localhost:5001/login")
    print(f"  3. Login with the credentials above")
    print(f"  4. You'll be redirected to the student dashboard")
    print("="*60)
    
    client.close()

if __name__ == '__main__':
    try:
        create_test_student()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
