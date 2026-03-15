from collections import deque, Counter
import numpy as np
import time

class IdentityTracker:
    def __init__(self, history_length=10, patience=15):
        """
        history_length: How many past frames to remember for voting.
        patience: How many frames to keep saying "Madhan" even if AI says "Unknown".
        """
        self.history_length = history_length
        self.patience = patience 
        
        self.active_tracks = {} 
        self.frame_count = 0

    def clean_old_tracks(self):
        """Decrease patience for all tracks. Remove if patience is 0."""
        self.frame_count += 1
        
        keys_to_delete = []

        for face_id in self.active_tracks:
            self.active_tracks[face_id]['patience'] -= 1
            if self.active_tracks[face_id]['patience'] <= 0:
                keys_to_delete.append(face_id)
        
        for k in keys_to_delete:
            del self.active_tracks[k]

    def get_stable_name(self, face_box_center, current_name):
        """
        Logic:
        1. If current_name is KNOWN -> Update track, refill patience.
        2. If current_name is UNKNOWN -> Check track. If track exists & has patience, return OLD Name.
        """
        cx, cy = face_box_center
        grid_x, grid_y = int(cx // 80), int(cy // 80) 
        face_id = f"{grid_x}_{grid_y}"

       
        if current_name != "Unknown":
            self.active_tracks[face_id] = {
                'name': current_name,
                'patience': self.patience 
            }
            return current_name

     
        if face_id in self.active_tracks:
            saved_info = self.active_tracks[face_id]
            if saved_info['patience'] > 0:
               
                return saved_info['name']
        
    
        return "Unknown"