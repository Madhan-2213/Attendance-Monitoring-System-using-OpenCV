from flask import Blueprint, render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_required
from src.database import Database
from src.detector import FaceDetector
from models import mongo
from datetime import datetime, timedelta
import cv2
import io
import csv
import numpy as np
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# Import the camera getter from main route to share the same camera
from routes.main import get_camera 

students_bp = Blueprint('students', __name__)

@students_bp.route('/students')
@login_required
def list_students():
    db = Database()
    names, _, register_numbers = db.get_known_data()
    
    # Group by register number (deduplicate)
    student_dict = {}
    for i, reg_num in enumerate(register_numbers):
        if reg_num and reg_num not in student_dict:
            student_dict[reg_num] = names[i]
    
    # Create student list with unique register numbers
    student_list = [{'id': i+1, 'name': name, 'register_number': reg_num} 
                   for i, (reg_num, name) in enumerate(sorted(student_dict.items()))]
    return render_template('students.html', students=student_list)

@students_bp.route('/add_student', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        name = request.form.get('name')
        
        # 1. Get the Camera Instance
        camera = get_camera()
        
        # 2. Grab the Raw Frame (Snapshot)
        frame = camera.get_raw_frame()
        
        if frame is None:
            flash("Error: Could not access camera.", "danger")
            return redirect(url_for('students.add_student'))

        # 3. Detect Face
        detector = FaceDetector()
        faces = detector.detect_faces(frame)
        
        if len(faces) == 0:
            flash("No face detected! Please look closer.", "warning")
        elif len(faces) > 1:
            flash("Multiple faces detected! Please stand alone.", "warning")
        else:
            # 4. Save to Database
            # Select the largest face (in case of background noise)
            face = max(faces, key=lambda x: (x.bbox[2]-x.bbox[0]) * (x.bbox[3]-x.bbox[1]))
            
            db = Database()
            db.add_student(name, face.embedding)
            
            # Reload camera database so new student is recognized immediately
            camera.reload_database()
            
            flash(f"Success! {name} registered successfully.", "success")
            return redirect(url_for('students.list_students'))

    return render_template('add_student.html')

@students_bp.route('/delete_student/<string:name>')
@login_required
def delete_student(name):
    db = Database()
    
    # Delete all variants of the name (name, name_Far, name_Robust)
    variants = [name, f"{name}_Far", f"{name}_Robust"]
    deleted = False
    
    for variant in variants:
        if db.delete_student(variant):
            deleted = True
    
    # Reload camera database after deletion
    camera = get_camera()
    camera.reload_database()
    
    if deleted:
        flash(f'Student {name} deleted (all variants removed).', 'success')
    else:
        flash(f'Error finding {name}.', 'danger')
    return redirect(url_for('students.list_students'))

@students_bp.route('/student/<string:name>')
@login_required
def student_profile(name):
    # Normalize name for database queries (check both with and without suffixes)
    name_variants = [name, f"{name}_Far", f"{name}_Robust"]
    
    # Get attendance history for all name variants
    attendance_history = []
    for variant in name_variants:
        logs = list(mongo.db.attendance_logs.find({'name': variant}).sort('timestamp', -1))
        attendance_history.extend(logs)
    
    # Also check for records with the normalized name (without suffix)
    base_logs = list(mongo.db.attendance_logs.find({'name': name}).sort('timestamp', -1))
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
    
    # Calculate attendance rate (last 30 days) - cap at 100%
    thirty_days_ago = datetime.now() - timedelta(days=30)
    last_seen = attendance_history[0]['timestamp'].strftime('%Y-%m-%d %H:%M:%S') if attendance_history else 'Never'
    attendance_rate = min(round((total_attendance / 30 * 100), 1), 100.0) if total_attendance > 0 else 0
    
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
    
    return render_template('student_profile.html',
                          student_name=name,
                          attendance_history=attendance_history,
                          total_attendance=total_attendance,
                          attendance_rate=attendance_rate,
                          last_seen=last_seen,
                          chart_data=chart_data)

@students_bp.route('/student/<string:name>/mark_attendance', methods=['POST'])
@login_required
def mark_student_attendance(name):
    """Manually mark attendance for a specific student"""
    data = request.get_json()
    status = data.get('status', 'present')
    
    # Check if already marked today
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    existing = mongo.db.attendance_logs.find_one({
        'name': name,
        'timestamp': {'$gte': today_start},
        'manual': True
    })
    
    if existing:
        return jsonify({'success': False, 'message': f'{name} already manually marked today'})
    
    # Mark attendance
    if status == 'present':
        mongo.db.attendance_logs.insert_one({
            'name': name,
            'timestamp': datetime.now(),
            'status': 'present',
            'manual': True
        })
        return jsonify({'success': True, 'message': f'{name} marked as Present'})
    else:
        # For absent, just acknowledge (don't log)
        return jsonify({'success': True, 'message': f'{name} marked as Absent (not logged in system)'})

@students_bp.route('/retrain/<string:name>', methods=['GET', 'POST'])
@login_required
def retrain_face(name):
    if request.method == 'POST':
        embeddings_data = request.form.get('embeddings')
        
        if not embeddings_data:
            return jsonify({'success': False, 'message': 'Please complete face capture (10 photos required).'})
        
        # Delete old embedding
        db = Database()
        db.delete_student(name)
        
        # Add new embedding
        import json
        embeddings_list = json.loads(embeddings_data)
        embeddings = np.array(embeddings_list)
        mean_embedding = np.mean(embeddings, axis=0)
        mean_embedding = mean_embedding / np.linalg.norm(mean_embedding)
        
        db.add_student(name, mean_embedding)
        
        # Reload camera database so updated face is recognized immediately
        camera = get_camera()
        camera.reload_database()
        
        return jsonify({'success': True, 'message': f'{name} face re-trained successfully!'})
    
    return render_template('retrain_face.html', student_name=name)

@students_bp.route('/export/<string:name>/<string:format>')
@login_required
def export_attendance(name, format):
    # Get attendance records for all name variants
    name_variants = [name, f"{name}_Far", f"{name}_Robust"]
    
    attendance_history = []
    for variant in name_variants:
        logs = list(mongo.db.attendance_logs.find({'name': variant}).sort('timestamp', 1))
        attendance_history.extend(logs)
    
    # Remove duplicates
    seen = set()
    unique_history = []
    for log in attendance_history:
        log_key = (log['timestamp'], log['name'])
        if log_key not in seen:
            seen.add(log_key)
            unique_history.append(log)
    
    attendance_history = sorted(unique_history, key=lambda x: x['timestamp'])
    
    if format == 'csv':
        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['#', 'Name', 'Date', 'Time', 'Status'])
        
        for idx, log in enumerate(attendance_history, 1):
            writer.writerow([
                idx,
                log['name'],
                log['timestamp'].strftime('%Y-%m-%d'),
                log['timestamp'].strftime('%H:%M:%S'),
                'Present'
            ])
        
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode('utf-8')),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'{name}_attendance.csv'
        )
    
    elif format == 'pdf':
        # Create PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title = Paragraph(f"<b>Attendance Report: {name}</b>", styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 12))
        
        # Add summary
        total_days = len(set([log['timestamp'].date() for log in attendance_history]))
        summary = Paragraph(f"Total Attendance Days: <b>{total_days}</b><br/>Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                           styles['Normal'])
        elements.append(summary)
        elements.append(Spacer(1, 20))
        
        # Create table
        data = [['#', 'Date', 'Time', 'Status']]
        for idx, log in enumerate(attendance_history, 1):
            data.append([
                str(idx),
                log['timestamp'].strftime('%Y-%m-%d'),
                log['timestamp'].strftime('%H:%M:%S'),
                'Present'
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        elements.append(table)
        doc.build(elements)
        
        buffer.seek(0)
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'{name}_attendance.pdf'
        )
    
    return redirect(url_for('students.student_profile', name=name))