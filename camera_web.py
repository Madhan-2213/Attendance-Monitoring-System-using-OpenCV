import cv2
import numpy as np
from config import *
from src.detector import FaceDetector
from src.database import Database
from src.enhancer import ImageEnhancer
from src.tracker import IdentityTracker
from src.liveness import LivenessDetector
from models import mongo
from datetime import datetime, date
from flask import current_app

# Keep daily reset state in memory (persistent across requests only while the server runs)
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

class VideoCamera(object):
    def __init__(self, app_context):
        # 1. SETUP CAMERA
        self.cap = cv2.VideoCapture(CAMERA_ID)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        
        # 2. LOAD AI MODULES (Same as main.py)
        self.detector = FaceDetector()
        self.db_pickle = Database()
        self.enhancer = ImageEnhancer()
        self.tracker = IdentityTracker(history_length=10, patience=20) # Matched main.py
        self.liveness = LivenessDetector(buffer_size=12) # Matched main.py
        
        self.known_names, self.known_embeddings, _ = self.db_pickle.get_known_data()  # Ignore register_numbers
        self.app_context = app_context 

        # Optimization Variables
        self.frame_count = 0
        self.skip_frames = 3 # Process every 4th frame (Smooth video, low CPU)
        self.last_results = [] 

    def __del__(self):
        self.cap.release()

    def reload_database(self):
        """Reload known faces from database (call after adding new students)"""
        self.known_names, self.known_embeddings, _ = self.db_pickle.get_known_data()
        print(f"Database reloaded: {len(self.known_names)} students now in memory.")

    def get_frame(self):
        ret, frame = self.cap.read()
        if not ret: return None
        
        self.current_frame = frame.copy()
        
        # --- FEATURE 1: DIGITAL ZOOM (From main.py) ---
       
        h, w, _ = frame.shape
        start_row, start_col = int(h * 0.15), int(w * 0.15)
        end_row, end_col = int(h * 0.85), int(w * 0.85)
        cropped = frame[start_row:end_row, start_col:end_col]
        frame = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_CUBIC)
       

        self.frame_count += 1

        # --- PROCESS ONLY EVERY 4th FRAME ---
        if self.frame_count % (self.skip_frames + 1) == 0:
            
            # 1. Enhance & Sharpen
            process_frame, _ = self.enhancer.auto_enhance(frame)
            self.tracker.clean_old_tracks()
            
            kernel = np.array([[0, -1, 0], [-1, 5,-1], [0, -1, 0]])
            process_frame = cv2.filter2D(process_frame, -1, kernel)
            
            # 2. Detect
            faces = self.detector.detect_faces(process_frame)
            
            current_results = []
            
            if len(self.known_names) > 0 and len(faces) > 0:
                known_embeddings_norm = np.array(self.known_embeddings)
                known_embeddings_norm = known_embeddings_norm / np.linalg.norm(known_embeddings_norm, axis=1, keepdims=True)

                for face in faces:
                    bbox = face.bbox.astype(int)
                    center = ((bbox[0]+bbox[2])//2, (bbox[1]+bbox[3])//2)

                    # --- A. LIVENESS CHECK (From main.py) ---
                    is_real = True
                    if ENABLE_LIVENESS:
                        is_real = self.liveness.check_liveness(center, face.kps)
                    
                    if is_real is False:
                        current_results.append({'bbox': bbox, 'text': 'FAKE / PHOTO', 'color': (0,0,255)})
                        continue 
                    
                    if is_real == "Analyzing":
                        current_results.append({'bbox': bbox, 'text': 'Analyzing...', 'color': (0,255,255)})
                        continue 

                    # --- B. RECOGNITION ---
                    live_emb = face.embedding / np.linalg.norm(face.embedding)
                    similarities = np.dot(known_embeddings_norm, live_emb)
                    best_idx = np.argmax(similarities)
                    score = similarities[best_idx]
                    
                    name = "Unknown"
                    if score > RECOGNITION_THRESHOLD:
                        name = self.known_names[best_idx]
                    
                    final_name = self.tracker.get_stable_name(center, name)
                    
                    # --- C. DATABASE LOGGING ---
                    if final_name != "Unknown":
                        self.save_to_db(final_name, score)

                    color = (0, 255, 0) if final_name != "Unknown" else (0, 0, 255)
                    current_results.append({'bbox': bbox, 'text': final_name, 'color': color})
            
            
            self.last_results = current_results

       
        for res in self.last_results:
            bbox = res['bbox']
            cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), res['color'], 2)
            cv2.putText(frame, res['text'], (bbox[0], bbox[1]-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, res['color'], 2)

        ret, jpeg = cv2.imencode('.jpg', frame)
        return jpeg.tobytes()

    def save_to_db(self, name, score):
        """Web version of attendance marking"""
       
        if "_Far" in name: name = name.replace("_Far", "")
        if "_Robust" in name: name = name.replace("_Robust", "")
        name = name.strip()

        with self.app_context:
            # Reset the attendance collection once per day so entries start fresh at midnight.
            _reset_attendance_logs_daily()

            today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

            existing = mongo.db.attendance_logs.find_one({
                'name': name,
                'timestamp': {'$gte': today_start}
            })
            
            if not existing:
                mongo.db.attendance_logs.insert_one({
                    'name': name,
                    'confidence': float(score),
                    'timestamp': datetime.now(),
                    'status': 'Present'
                })
                print(f"WEB LOG: {name} marked present.")
                
    def get_raw_frame(self):
        """Returns the raw OpenCV image (not JPEG bytes)"""
        return self.current_frame