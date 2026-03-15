from flask import Blueprint, render_template, Response, jsonify, current_app, send_file
from flask_login import login_required, current_user
from models import mongo
from camera_web import VideoCamera
from datetime import datetime, timedelta, date
from src.database import Database
import io
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

_last_daily_reset_date = None

def _reset_attendance_logs_daily():
    global _last_daily_reset_date
    today = date.today()
    if _last_daily_reset_date == today:
        return

    today_start = datetime.combine(today, datetime.min.time())
    try:
        mongo.db.attendance_logs.delete_many({'timestamp': {'$lt': today_start}})
        _last_daily_reset_date = today
        print(f"Daily reset: Cleared attendance logs before {today_start}")
    except Exception as e:
        print(f"Failed daily attendance reset: {e}")

main = Blueprint('main', __name__)

# --- NEW: GLOBAL VARIABLE TO STORE CAMERA ---
camera_instance = None 

def get_camera():
    """Singleton: Only load the heavy AI once!"""
    global camera_instance
    if camera_instance is None:
        print("⚡ Starting AI Engine (Singleton)...")
        # Pass app_context so DB works inside threads
        camera_instance = VideoCamera(current_app._get_current_object().app_context())
    return camera_instance

@main.route('/dashboard')
@login_required
def dashboard():
    # Ensure attendance logs are reset daily at midnight
    _reset_attendance_logs_daily()

    total_logs = mongo.db.attendance_logs.count_documents({})
    recent_logs = list(mongo.db.attendance_logs.find().sort('timestamp', -1).limit(10))
    
    # Get today's attendance
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = len(set([log['name'] for log in mongo.db.attendance_logs.find({'timestamp': {'$gte': today_start}})]))
    
    # Get total students (based on unique register numbers)
    face_db = Database()
    names, embeddings, register_numbers = face_db.get_known_data()
    # Count unique non-empty register numbers
    unique_registers = set(reg for reg in register_numbers if reg)
    total_students = len(unique_registers) if unique_registers else len(embeddings)
    
    # Calculate attendance rate - cap at 100%
    attendance_rate = min(round((today_count / total_students * 100) if total_students > 0 else 0, 1), 100.0)
    
    return render_template('dashboard.html', 
                          total=total_logs, 
                          logs=recent_logs, 
                          user=current_user,
                          today_count=today_count,
                          total_students=total_students,
                          attendance_rate=attendance_rate)

@main.route('/manual_attendance', methods=['POST'])
@login_required
def manual_attendance():
    """Manually mark attendance for a student"""
    data = request.get_json()
    register_number = data.get('register_number')
    status = data.get('status')  # 'present' or 'absent'
    
    if not register_number:
        return jsonify({'success': False, 'message': 'Register number is required'})
    
    # Get student by register number
    face_db = Database()
    names, _, register_numbers = face_db.get_known_data()
    
    student_name = None
    for i, reg_num in enumerate(register_numbers):
        if reg_num == register_number:
            student_name = names[i]
            break
    
    if not student_name:
        return jsonify({'success': False, 'message': 'Student not found with this register number'})
    
    # Check if already marked today
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    existing = mongo.db.attendance_logs.find_one({
        'name': student_name,
        'timestamp': {'$gte': today_start},
        'manual': True
    })
    
    if existing:
        return jsonify({'success': False, 'message': f'{student_name} already manually marked today'})
    
    # Mark attendance
    if status == 'present':
        mongo.db.attendance_logs.insert_one({
            'name': student_name,
            'register_number': register_number,
            'timestamp': datetime.now(),
            'status': 'present',
            'manual': True
        })
        return jsonify({'success': True, 'message': f'{student_name} marked as Present'})
    else:
        # Log absent as well
        mongo.db.attendance_logs.insert_one({
            'name': student_name,
            'register_number': register_number,
            'timestamp': datetime.now(),
            'status': 'absent',
            'manual': True
        })
        return jsonify({'success': True, 'message': f'{student_name} marked as Absent'})

@main.route('/get_students_for_attendance')
@login_required
def get_students_for_attendance():
    """Get list of students with register numbers for manual attendance"""
    face_db = Database()
    names, _, register_numbers = face_db.get_known_data()
    
    students = []
    student_dict = {}
    for i, reg_num in enumerate(register_numbers):
        if reg_num and reg_num not in student_dict:
            student_dict[reg_num] = names[i]
    
    for reg_num, name in sorted(student_dict.items()):
        students.append({'register_number': reg_num, 'name': name})
    
    return jsonify({'students': students})

@main.route('/attendance_logs')
@login_required
def attendance_logs():
    """Attendance logs page - show all students with attendance status"""
    from datetime import datetime

    # Reset logs daily at midnight (keeps only today's entries)
    _reset_attendance_logs_daily()

    # Get all students from database
    face_db = Database()
    names, embeddings, register_numbers = face_db.get_known_data()
    
    # Get today's date
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Build student list with attendance status
    students_data = []
    for i, name in enumerate(names):
        reg_num = register_numbers[i] if i < len(register_numbers) else ''
        
        # Check if student has attendance today
        attendance = mongo.db.attendance_logs.find_one({
            'name': name,
            'timestamp': {'$gte': today}
        })
        
        students_data.append({
            'name': name,
            'register_number': reg_num,
            'status': attendance.get('status', 'present') if attendance else None,
            'manual': attendance.get('manual', False) if attendance else False,
            'has_attendance': attendance is not None,
            'timestamp': attendance.get('timestamp') if attendance else None
        })
    
    return render_template('attendance_logs.html', students=students_data, today=datetime.now().strftime('%Y-%m-%d'))

@main.route('/mark_manual_attendance', methods=['POST'])
@login_required
def mark_manual_attendance():
    """Mark manual attendance for a student"""
    from flask import request
    from datetime import datetime

    # Reset logs daily at midnight (keeps only today's entries)
    _reset_attendance_logs_daily()

    data = request.get_json()
    name = data.get('name')
    register_number = data.get('register_number')
    status = data.get('status')
    
    if not name or not status:
        return jsonify({'success': False, 'message': 'Missing name or status'})
    
    try:
        # Check if attendance already exists for today
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = datetime.now().replace(hour=23, minute=59, second=59, microsecond=999999)
        
        existing = mongo.db.attendance_logs.find_one({
            'name': name,
            'timestamp': {'$gte': today_start, '$lte': today_end}
        })
        
        if existing:
            # Update existing record
            mongo.db.attendance_logs.update_one(
                {'_id': existing['_id']},
                {'$set': {'status': status, 'manual': True}}
            )
            message = f'Updated attendance for {name}'
        else:
            # Create new record
            mongo.db.attendance_logs.insert_one({
                'name': name,
                'register_number': register_number,
                'timestamp': datetime.now(),
                'status': status,
                'manual': True
            })
            message = f'Marked {name} as {status}'
        
        return jsonify({'success': True, 'message': message})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@main.route('/update_attendance_status', methods=['POST'])
@login_required
def update_attendance_status():
    """Update attendance status from checkbox"""
    from flask import request
    from bson.objectid import ObjectId
    
    data = request.get_json()
    log_id = data.get('log_id')
    status = data.get('status')
    
    if not log_id or not status:
        return jsonify({'success': False, 'message': 'Missing log_id or status'})
    
    try:
        # Update the attendance record
        result = mongo.db.attendance_logs.update_one(
            {'_id': ObjectId(log_id)},
            {'$set': {'status': status, 'manual': True}}
        )
        
        if result.modified_count > 0:
            return jsonify({'success': True, 'message': 'Attendance updated successfully'})
        else:
            return jsonify({'success': False, 'message': 'No changes made'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@main.route('/update_logs')
@login_required
def update_logs():
    # Ensure attendance logs are reset daily at midnight
    _reset_attendance_logs_daily()

    total_logs = mongo.db.attendance_logs.count_documents({})
    recent_logs = list(mongo.db.attendance_logs.find().sort('timestamp', -1).limit(10))
    
    # Today's stats
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_count = len(set([log['name'] for log in mongo.db.attendance_logs.find({'timestamp': {'$gte': today_start}})]))
    
    # Total students (based on unique register numbers)
    face_db = Database()
    names, embeddings, register_numbers = face_db.get_known_data()
    # Count unique non-empty register numbers
    unique_registers = set(reg for reg in register_numbers if reg)
    total_students = len(unique_registers) if unique_registers else len(embeddings)
    
    # Attendance rate - cap at 100%
    attendance_rate = min(round((today_count / total_students * 100) if total_students > 0 else 0, 1), 100.0)
    
    logs_data = []
    for log in recent_logs:
        logs_data.append({
            'name': log['name'],
            'time': log['timestamp'].strftime('%H:%M:%S'),
            'date': log['timestamp'].strftime('%Y-%m-%d'),
            'status': log.get('status', 'present'),
            'manual': log.get('manual', False)
        })
    return jsonify({
        'total': total_logs, 
        'logs': logs_data,
        'today_count': today_count,
        'total_students': total_students,
        'attendance_rate': attendance_rate
    })

def gen(camera):
    while True:
        frame = camera.get_frame()
        if frame:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n')

@main.route('/video_feed')
@login_required
def video_feed():
    # Use the Singleton getter instead of creating new VideoCamera()
    return Response(gen(get_camera()),
                    mimetype='multipart/x-mixed-replace; boundary=frame')