import numpy as np
from collections import deque

class LivenessDetector:
    def __init__(self, buffer_size=20):
        self.buffer_size = buffer_size
        self.face_tracks = {} 
    
    def check_liveness(self, face_box_center, landmarks):
        """
        Uses 3D Geometric Variance to distinguish flat photos from 3D faces.
        """
        cx, cy = face_box_center
        face_id = f"{int(cx // 80)}_{int(cy // 80)}"
        
        if face_id not in self.face_tracks:
            self.face_tracks[face_id] = deque(maxlen=self.buffer_size)
        
        left_eye = landmarks[0]
        right_eye = landmarks[1]
        nose = landmarks[2]
        
        dist_l_n = np.linalg.norm(left_eye - nose)
        dist_r_n = np.linalg.norm(right_eye - nose)
        
        
        if dist_r_n == 0: dist_r_n = 0.001
        
        yaw_ratio = dist_l_n / dist_r_n
        self.face_tracks[face_id].append(yaw_ratio)
        
        
        if len(self.face_tracks[face_id]) < self.buffer_size:
            return "Analyzing"
        
        yaw_variance = np.var(self.face_tracks[face_id]) * 1000 

       
        print(f"Variance: {yaw_variance:.4f}") 
        if yaw_variance < 0.05: 
            return False 
        else:
            return True 