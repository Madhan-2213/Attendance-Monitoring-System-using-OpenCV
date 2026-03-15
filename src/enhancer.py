import cv2
import numpy as np
from config import LOW_LIGHT_THRESHOLD, GAMMA_VALUE

class ImageEnhancer:
    def __init__(self):
        self.clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))

    def calculate_brightness(self, frame):
        """
        Returns the average brightness of the frame (0-255).
        """
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        _, _, v = cv2.split(hsv)
        return np.mean(v)

    def remove_glare(self, frame):
        """
        Apply CLAHE to reduce shine/glare and normalize lighting.
        Best for 'High Shine' conditions.
        """
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
        
        l, a, b = cv2.split(lab)
        
        l_enhanced = self.clahe.apply(l)
        
        lab_enhanced = cv2.merge((l_enhanced, a, b))
        result = cv2.cvtColor(lab_enhanced, cv2.COLOR_LAB2BGR)
        return result

    def brighten_low_light(self, frame):
        """
        Apply Gamma Correction to brighten dark images without washing them out.
        """
        invGamma = 1.0 / GAMMA_VALUE
        table = np.array([((i / 255.0) ** invGamma) * 255
                          for i in np.arange(0, 256)]).astype("uint8")

       
        return cv2.LUT(frame, table)

    def auto_enhance(self, frame):
        """
        Automatically decides whether to brighten or reduce glare.
        """
        avg_brightness = self.calculate_brightness(frame)
        
        status = "Normal"
        
        if avg_brightness < LOW_LIGHT_THRESHOLD:
            
            frame = self.brighten_low_light(frame)
            status = "Low Light Enhanced"
            
        else:
            frame = self.remove_glare(frame)
            if avg_brightness > 180:
                status = "Glare Reduced"
        
        return frame, status