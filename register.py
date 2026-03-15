# import cv2
# import numpy as np
# from src.detector import FaceDetector
# from src.database import Database
# from config import CAMERA_ID

# def register_student():
#     print("--- Student Registration Mode ---")
    
#     # 1. Ask for Name
#     name = input("Enter Student Name: ").strip()
#     if not name:
#         print("Name cannot be empty.")
#         return

#     # 2. Init System
#     detector = FaceDetector()
#     db = Database()
#     cap = cv2.VideoCapture(CAMERA_ID)

#     print("Please look at the camera. Press 'S' to Save face, 'Q' to Quit.")

#     while True:
#         ret, frame = cap.read()
#         if not ret: break

#         # Detect faces
#         faces = detector.detect_faces(frame)
        
#         # Draw box only (don't draw names yet, we don't know them)
#         if len(faces) > 0:
#             # Sort by size (area) to get the largest face (the person closest to cam)
#             primary_face = max(faces, key=lambda x: (x.bbox[2]-x.bbox[0]) * (x.bbox[3]-x.bbox[1]))
            
#             bbox = primary_face.bbox.astype(int)
#             cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 255), 2)
#             cv2.putText(frame, "Press 'S' to Save", (bbox[0], bbox[1]-10), 
#                         cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

#         cv2.imshow("Registration", frame)
#         key = cv2.waitKey(1) & 0xFF

#         if key == ord('s') and len(faces) > 0:
#             # 3. Save the largest face
#             # primary_face.embedding is automatically calculated by InsightFace!
#             # It is a vector of 512 numbers representing unique features.
            
#             # Use the 'primary_face' we found earlier
#             embedding = primary_face.embedding
            
#             db.add_student(name, embedding)
#             print(f"Face captured for {name}!")
#             break

#         elif key == ord('q'):
#             print("Registration Cancelled.")
#             break

#     cap.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     register_student()