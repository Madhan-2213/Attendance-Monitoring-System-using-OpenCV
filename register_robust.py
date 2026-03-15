import cv2
import numpy as np
import time
from src.detector import FaceDetector
from src.database import Database
from config import CAMERA_ID

def get_averaged_embedding(detector, cap, num_samples=10):
    """
    Captures 'num_samples' frames and averages the face embeddings.
    This creates a robust profile that works from different angles.
    """
    embeddings = []
    print(f"Starting Capture... Please move your head slightly (Left/Right/Up/Down).")
    
    count = 0
    while count < num_samples:
        ret, frame = cap.read()
        if not ret: break

        faces = detector.detect_faces(frame)
        
        if len(faces) > 0:
            # Get largest face
            face = max(faces, key=lambda x: (x.bbox[2]-x.bbox[0]) * (x.bbox[3]-x.bbox[1]))
            
            # Add embedding to list
            embeddings.append(face.embedding)
            count += 1
            
            # Visual Feedback
            bbox = face.bbox.astype(int)
            cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 2)
            cv2.putText(frame, f"Capturing: {count}/{num_samples}", (bbox[0], bbox[1]-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "No Face Found", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        cv2.imshow("Robust Registration", frame)
        cv2.waitKey(100) # Small delay to allow movement

    # Calculate Average (Centroid)
    print("Calculating Average Embedding...")
    embeddings = np.array(embeddings)
    mean_embedding = np.mean(embeddings, axis=0)
    
    # Normalize the result (Crucial for Cosine Similarity)
    mean_embedding = mean_embedding / np.linalg.norm(mean_embedding)
    
    return mean_embedding

def register_student_robust():
    print("--- ROBUST Student Registration ---")
    name = input("Enter Student Name: ").strip()
    if not name: return

    detector = FaceDetector()
    db = Database()
    cap = cv2.VideoCapture(CAMERA_ID)

    print("Get ready...")
    time.sleep(1) # Give user a second

    # Capture the "Super Embedding"
    robust_embedding = get_averaged_embedding(detector, cap, num_samples=15)
    
    # Save to DB
    db.add_student(name, robust_embedding)
    print(f"Successfully saved robust profile for {name}!")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    register_student_robust()