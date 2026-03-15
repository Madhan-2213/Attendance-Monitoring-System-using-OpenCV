from app import app, bcrypt
from models import User

with app.app_context():
    # Check if admin exists
    admin_email = 'madhan@admin.com'
    if not User.get_by_username(admin_email):
        hashed_pw = bcrypt.generate_password_hash('Madhan@2213').decode('utf-8')
        User.create(admin_email, hashed_pw)
        print("Admin User Created Successfully!")
        print(f"Email: {admin_email}")
        print("Password: Madhan@2213")
    else:
        print("Admin already exists.")