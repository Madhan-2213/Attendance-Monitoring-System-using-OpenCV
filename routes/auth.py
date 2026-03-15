from flask import Blueprint, render_template, redirect, url_for, request, flash, Response, jsonify
from flask_login import login_user, logout_user, login_required
from models import User, mongo
from flask_bcrypt import Bcrypt
from src.database import Database
from src.detector import FaceDetector
from datetime import datetime
import cv2
import base64
import numpy as np

auth = Blueprint('auth', __name__)
bcrypt = Bcrypt()

@auth.route('/')
def index():
    """Root route - redirect to login"""
    return redirect(url_for('auth.login'))

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email') # Changed from username to email to match design
        password = request.form.get('password')
        
        # Try to find user by email first, then username for backward compatibility
        user = User.get_by_email(email) or User.get_by_username(email)
        
        if user and bcrypt.check_password_hash(user.password_hash, password):
            login_user(user)
            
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
            
            # Redirect based on role
            if user.role == 'student':
                return redirect(url_for('auth.student_dashboard'))
            else:
                return redirect(url_for('main.dashboard'))
        else:
            flash('Login failed. Check email or password.', 'danger')
            
    return render_template('login.html')

@auth.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        register_number = request.form.get('register_number')
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        embeddings_data = request.form.get('embeddings')
        
        # Check if user exists
        user_exists = User.get_by_email(email) or User.get_by_username(email)
        if user_exists:
            return jsonify({'success': False, 'message': 'Email already registered.'})
        
        # Check if face was captured
        if not embeddings_data:
            return jsonify({'success': False, 'message': 'Please complete face capture (10 photos required).'})
        
        # Create new student account with role='student'
        hashed_pw = bcrypt.generate_password_hash(password).decode('utf-8')
        User.create(email, hashed_pw, role='student', name=name, register_number=register_number)
        
        # Register face in attendance system with averaged embedding
        face_db = Database()
        import json
        embeddings_list = json.loads(embeddings_data)
        
        # Calculate averaged embedding (like register_robust.py)
        embeddings = np.array(embeddings_list)
        mean_embedding = np.mean(embeddings, axis=0)
        # Normalize for cosine similarity
        mean_embedding = mean_embedding / np.linalg.norm(mean_embedding)
        
        face_db.add_student(name, mean_embedding, register_number)
        
        # Reload camera database so new student is recognized immediately
        from routes.main import get_camera
        camera = get_camera()
        camera.reload_database()
        
        return jsonify({'success': True, 'message': 'Account created! Please login.'})
        
    return render_template('signup.html')

@auth.route('/capture_face', methods=['POST'])
def capture_face():
    """Capture face from webcam during signup - collects single embedding"""
    try:
        # Get image data from request
        data = request.get_json()
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'success': False, 'message': 'No image data received'})
        
        # Decode base64 image
        image_data = image_data.split(',')[1]  # Remove data:image/jpeg;base64,
        nparr = np.frombuffer(base64.b64decode(image_data), np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Detect face
        detector = FaceDetector()
        faces = detector.detect_faces(frame)
        
        if len(faces) == 0:
            return jsonify({'success': False, 'message': 'No face detected! Please look at the camera.'})
        elif len(faces) > 1:
            return jsonify({'success': False, 'message': 'Multiple faces detected! Please ensure only you are visible.'})
        else:
            # Get the largest face
            face = max(faces, key=lambda x: (x.bbox[2]-x.bbox[0]) * (x.bbox[3]-x.bbox[1]))
            
            # Return the embedding as a list (JSON serializable)
            embedding_list = face.embedding.tolist()
            
            return jsonify({
                'success': True, 
                'message': 'Face captured!',
                'embedding': embedding_list
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'})

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/student/dashboard')
@login_required
def student_dashboard():
    """Student dashboard to view their own attendance"""
    from flask_login import current_user
    from datetime import timedelta
    
    # Get current user's name and register number
    student_name = current_user.name
    register_number = current_user.register_number
    
    # Get all name variants for this student (handle suffixes like _Far, _Robust)
    name_variants = [student_name, f"{student_name}_Far", f"{student_name}_Robust"]
    
    # Get attendance history for all name variants
    attendance_history = []
    for variant in name_variants:
        logs = list(mongo.db.attendance_logs.find({'name': variant}).sort('timestamp', -1))
        attendance_history.extend(logs)
    
    # Also check for records with the normalized name (without suffix)
    base_logs = list(mongo.db.attendance_logs.find({'name': student_name}).sort('timestamp', -1))
    attendance_history.extend(base_logs)
    
    # Remove duplicates and sort
    seen = set()
    unique_history = []
    for log in attendance_history:
        log_key = (log['timestamp'], log['name'])
        if log_key not in seen:
            seen.add(log_key)
            unique_history.append(log)
    
    attendance_history = sorted(unique_history, key=lambda x: x['timestamp'], reverse=True)
    
    # Calculate stats
    total_attendance = len(set([log['timestamp'].date() for log in attendance_history]))
    
    # Calculate attendance for different time periods
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Count attendance by period
    today_attendance = len([log for log in attendance_history if log['timestamp'] >= today])
    week_attendance = len(set([log['timestamp'].date() for log in attendance_history if log['timestamp'] >= week_ago]))
    month_attendance = len(set([log['timestamp'].date() for log in attendance_history if log['timestamp'] >= month_ago]))
    
    # Last seen
    last_seen = attendance_history[0]['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if attendance_history else 'Never'
    
    # Attendance rate (last 30 days) - cap at 100%
    attendance_rate = min(round((month_attendance / 30 * 100), 1), 100.0) if month_attendance > 0 else 0
    
    # Prepare chart data (last 30 days)
    chart_dates = []
    chart_values = []
    for i in range(29, -1, -1):
        date = datetime.now().date() - timedelta(days=i)
        chart_dates.append(date.strftime('%m/%d'))
        # Check if attended that day
        attended = any(log['timestamp'].date() == date for log in attendance_history)
        chart_values.append(1 if attended else 0)
    
    chart_data = {
        'dates': chart_dates,
        'values': chart_values
    }
    
    # Get login history for this student (last 20 logins)
    login_history = list(mongo.db.login_history.find(
        {'email': current_user.email}
    ).sort('login_time', -1).limit(20))
    
    # Calculate total logins
    total_logins = mongo.db.login_history.count_documents({'email': current_user.email})
    
    return render_template('student_dashboard.html',
                          student_name=student_name,
                          register_number=register_number,
                          attendance_history=attendance_history[:50],  # Show last 50 records
                          total_attendance=total_attendance,
                          today_attendance=today_attendance,
                          week_attendance=week_attendance,
                          month_attendance=month_attendance,
                          attendance_rate=attendance_rate,
                          last_seen=last_seen,
                          chart_data=chart_data,
                          login_history=login_history,
                          total_logins=total_logins)