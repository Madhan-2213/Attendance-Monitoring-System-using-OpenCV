import cv2
import numpy as np
from insightface.app import FaceAnalysis
from config import DETECTION_THRESHOLD

class FaceDetector:
    def __init__(self):
        print("Initializing InsightFace Model (Checkpoints)...")
        # 1. RetinaFace (Detection)
        self.app = FaceAnalysis(name='buffalo_l')
        
        self.app.prepare(ctx_id=0, det_size=(640, 640))
        print("InsightFace Model Loaded Successfully.")
        
    def check_pose(self, face):
        """
        Returns True if face is looking straight (Good for recognition).
        Returns False if looking sideways/up/down (Bad for recognition).
        """
        kps = face.kps
        if kps is None: return False

        eye_center = (kps[0] + kps[1]) / 2
        mouth_center = (kps[3] + kps[4]) / 2
        nose = kps[2]

        eye_dist = np.linalg.norm(kps[0] - kps[1])
        left_dist = np.linalg.norm(nose - kps[0])
        right_dist = np.linalg.norm(nose - kps[1])
        
        ratio = left_dist / (right_dist + 1e-6)
        
        if ratio < 0.5 or ratio > 2.0:
            return False, "Side Profile"

        return True, "Good"

    def detect_faces(self, frame):
        """
        Input: BGR Image (Frame)
        Output: List of face objects (bbox, kps, embedding, score)
        """
        faces = self.app.get(frame)
        return faces

    def draw_results(self, frame, faces):
        """
        Draws bounding boxes and Names on the frame.
        """
        for face in faces:
            if face.det_score < DETECTION_THRESHOLD:
                continue

            bbox = face.bbox.astype(int)
            
            name = getattr(face, 'name', 'Unknown')
            color = (0, 255, 0) if name != 'Unknown' else (0, 0, 255)

            cv2.rectangle(frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), color, 2)

            if face.kps is not None:
                for kp in face.kps:
                    kp = kp.astype(int)
                    cv2.circle(frame, (kp[0], kp[1]), 2, (255, 0, 0), -1)
            
            display_text = f"{name} ({face.det_score:.2f})"
            
            cv2.putText(frame, display_text, (bbox[0], bbox[1]-10), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        return frame