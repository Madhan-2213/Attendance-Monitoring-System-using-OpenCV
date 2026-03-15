# import cv2
# import numpy as np
# from config import *
# from src.detector import FaceDetector
# from src.database import Database, AttendanceManager
# from src.enhancer import ImageEnhancer
# from src.tracker import IdentityTracker
# from src.liveness import LivenessDetector # NEW IMPORT

# def main():
#     print("--- Final Year Project: Active ---")
    
#     cap = cv2.VideoCapture(CAMERA_ID)
#     cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
#     cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
    
#     detector = FaceDetector()
#     db = Database()
#     attendance = AttendanceManager()
#     enhancer = ImageEnhancer()
#     tracker = IdentityTracker(history_length=10, patience=20)
#     liveness = LivenessDetector(buffer_size=12) # NEW: Init Liveness
    
#     known_names, known_embeddings = db.get_known_data()
#     print("System Ready. Anti-Spoofing Active.")

#     while True:
#         ret, frame = cap.read()
#         if not ret: break

#         # 1. DIGITAL ZOOM (Optional, keeping it if you used it)
#         h, w, _ = frame.shape
#         start_row, start_col = int(h * 0.15), int(w * 0.15)
#         end_row, end_col = int(h * 0.85), int(w * 0.85)
#         cropped = frame[start_row:end_row, start_col:end_col]
#         frame = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_CUBIC)

#         # 2. ENHANCE & SHARPEN
#         process_frame, _ = enhancer.auto_enhance(frame)
#         tracker.clean_old_tracks()
        
#         kernel = np.array([[0, -1, 0], [-1, 5,-1], [0, -1, 0]])
#         process_frame = cv2.filter2D(process_frame, -1, kernel)

#         # 3. DETECT
#         faces = detector.detect_faces(process_frame)
        
#         if len(known_names) > 0 and len(faces) > 0:
#             known_embeddings_norm = np.array(known_embeddings)
#             known_embeddings_norm = known_embeddings_norm / np.linalg.norm(known_embeddings_norm, axis=1, keepdims=True)

#             for face in faces:
#                 bbox = face.bbox.astype(int)
#                 center = ((bbox[0]+bbox[2])//2, (bbox[1]+bbox[3])//2)

#                 # --- A. LIVENESS CHECK ---
#                 if ENABLE_LIVENESS:
#                     is_real = liveness.check_liveness(center, face.kps)
                    
#                     if is_real == "Analyzing":
#                         cv2.putText(frame, "Analyzing...", (bbox[0], bbox[1]-20), 
#                                     cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
#                         # CRITICAL: Do not mark attendance yet. Skip to next face.
#                         continue 
                    
#                     elif is_real == False:
#                         # FAKE detected
#                         cv2.putText(frame, "FAKE / PHOTO", (bbox[0], bbox[1]-20), 
#                                     cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
#                         cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 0, 255), 3)
#                         # CRITICAL: This 'continue' stops the code from going down to 'mark_attendance'
#                         continue  # Do not mark attendance!

#                 # --- B. IF REAL -> RECOGNIZE ---
#                 # (Only runs if is_real == True)
#                 live_emb = face.embedding
#                 live_emb = live_emb / np.linalg.norm(live_emb)
#                 similarities = np.dot(known_embeddings_norm, live_emb)
#                 best_match_index = np.argmax(similarities)
#                 best_score = similarities[best_match_index]

#                 raw_name = "Unknown"
#                 if best_score > RECOGNITION_THRESHOLD:
#                     raw_name = known_names[best_match_index]

#                 final_name = tracker.get_stable_name(center, raw_name)
#                 face.name = final_name

#                 if final_name != "Unknown":
#                     status = attendance.mark_attendance(final_name)
#                     color = (0, 255, 0)
#                     if status == "Marked":
#                          cv2.putText(frame, "Saved!", (bbox[0], bbox[1]-50), 
#                                     cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
#                 else:
#                     color = (0, 0, 255) # Red for Unknown

#                 # Draw Box (Only for Real faces)
#                 cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), color, 2)
#                 cv2.putText(frame, f"{final_name}", (bbox[0], bbox[1]-10), 
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
#         else:
#             # Draw empty boxes for unknowns if needed
#             pass

#         cv2.imshow("Final Project Demo", frame)
#         if cv2.waitKey(1) & 0xFF == ord('q'): break

#     cap.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     main()