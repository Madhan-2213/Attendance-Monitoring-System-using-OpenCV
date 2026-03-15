from flask_pymongo import PyMongo
from flask_login import UserMixin
from datetime import datetime
from bson.objectid import ObjectId

mongo = PyMongo()

# User class for Flask-Login
class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data.get('username', user_data.get('email'))
        self.email = user_data.get('email', user_data.get('username'))
        self.password_hash = user_data['password_hash']
        self.role = user_data.get('role', 'admin')  # 'admin' or 'student'
        self.name = user_data.get('name', '')
        self.register_number = user_data.get('register_number', '')
    
    @staticmethod
    def get_by_id(user_id):
        try:
            from bson.objectid import ObjectId
            user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
            return User(user_data) if user_data else None
        except:
            return None
    
    @staticmethod
    def get_by_username(username):
        user_data = mongo.db.users.find_one({'username': username})
        return User(user_data) if user_data else None
    
    @staticmethod
    def get_by_email(email):
        user_data = mongo.db.users.find_one({'email': email})
        return User(user_data) if user_data else None
    
    @staticmethod
    def create(email, password_hash, role='admin', name='', register_number=''):
        result = mongo.db.users.insert_one({
            'email': email,
            'username': email,  # Keep for backward compatibility
            'password_hash': password_hash,
            'role': role,
            'name': name,
            'register_number': register_number,
            'created_at': datetime.now()
        })
        return result.inserted_id

# AttendanceLog - No class needed, just use mongo.db.attendance_logs directly