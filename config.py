import os
import datetime
# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
CHECKPOINTS_DIR = os.path.join(BASE_DIR, "checkpoints")

# Database Paths
DB_PATH = os.path.join(DATA_DIR, "embeddings.pkl")
LOG_DIR = DATA_DIR
LOG_FILE_TEMPLATE = "attendance_{date}.csv"

# Camera Settings
CAMERA_ID = 0  
FRAME_WIDTH = 720
FRAME_HEIGHT = 480

# AI Parameters
DETECTION_THRESHOLD = 0.5    
RECOGNITION_THRESHOLD = 0.45  
LIVENESS_THRESHOLD = 0.9     

# 4-5 Meter Enhancement triggers
MIN_FACE_WIDTH = 40         
USE_LOW_LIGHT_ENHANCE = True 
USE_SUPER_RES = True        

# LOGGING SETTINGS
# NOTE: LOG_PATH is generated per day (rotates at midnight). Use get_log_path_for_date to compute the current file.
TODAY_STR = datetime.datetime.now().strftime("%Y-%m-%d")
LOG_PATH = os.path.join(DATA_DIR, f"attendance_{TODAY_STR}.csv")

def get_log_path_for_date(date_obj=None):
    """Return the attendance log file path for the given date."""
    if date_obj is None:
        date_obj = datetime.datetime.now()
    date_str = date_obj.strftime("%Y-%m-%d")
    return os.path.join(LOG_DIR, LOG_FILE_TEMPLATE.format(date=date_str))

ATTENDANCE_COOLDOWN = 60 
LOW_LIGHT_THRESHOLD = 60  
HIGH_GLARE_THRESHOLD = 200 

# Gamma value for low light (Lower value = Brighter image)
GAMMA_VALUE = 0.5

# SECURITY SETTINGS
ENABLE_LIVENESS = False  