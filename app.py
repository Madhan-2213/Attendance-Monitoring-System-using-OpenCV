from flask import Flask
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from models import mongo, User
from routes.students import students_bp

# Import the Blueprints (The new files we created)
from routes.auth import auth
from routes.main import main

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret_key_change_this_for_production'
app.config['MONGO_URI'] = 'mongodb://localhost:27017/attendance_db'

# Initialize Extensions
mongo.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login' # If not logged in, go here

@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Register the routes
app.register_blueprint(auth)
app.register_blueprint(main)
app.register_blueprint(students_bp)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=False, threaded=True)