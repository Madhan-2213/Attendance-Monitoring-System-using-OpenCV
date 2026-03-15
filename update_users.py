# """
# Script to update existing users in the database with role field
# This adds the 'role', 'email', 'name', and 'register_number' fields to existing users
# """
# from pymongo import MongoClient
# from datetime import datetime

# def update_existing_users():
#     # Connect to MongoDB
#     client = MongoClient('mongodb://localhost:27017/')
#     db = client['attendance_db']
    
#     print("Updating existing users in the database...")
    
#     # Get all users
#     users = db.users.find({})
    
#     updated_count = 0
#     for user in users:
#         # Prepare update data
#         update_data = {}
        
#         # Add email if not present (use username as email)
#         if 'email' not in user:
#             update_data['email'] = user.get('username', '')
        
#         # Add role if not present (default to admin for existing users)
#         if 'role' not in user:
#             update_data['role'] = 'admin'
        
#         # Add name if not present
#         if 'name' not in user:
#             update_data['name'] = user.get('username', '').split('@')[0]
        
#         # Add register_number if not present
#         if 'register_number' not in user:
#             update_data['register_number'] = ''
        
#         # Update the user if there are changes
#         if update_data:
#             db.users.update_one(
#                 {'_id': user['_id']},
#                 {'$set': update_data}
#             )
#             updated_count += 1
#             print(f"Updated user: {user.get('username', 'Unknown')}")
    
#     print(f"\n✓ Successfully updated {updated_count} users")
#     print("All existing users now have role='admin' by default")
    
#     client.close()

# if __name__ == '__main__':
#     try:
#         update_existing_users()
#     except Exception as e:
#         print(f"Error: {e}")
