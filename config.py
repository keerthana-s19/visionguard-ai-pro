import os

# ==========================================
# VisionGuard AI v4.0 - Configuration Settings
# ==========================================

# Directory Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCREENSHOT_DIR = os.path.join(BASE_DIR, "screenshots")
RECORDING_DIR = os.path.join(BASE_DIR, "recordings")
LOG_DIR = os.path.join(BASE_DIR, "logs")

for path in [SCREENSHOT_DIR, RECORDING_DIR, LOG_DIR]:
    os.makedirs(path, exist_ok=True)

LOG_FILE_PATH = os.path.join(LOG_DIR, "incident_log.csv")

# Restricted Zone Coordinates (x1, y1, x2, y2)
ZONE_X1 = 350
ZONE_Y1 = 150
ZONE_X2 = 930
ZONE_Y2 = 620

# System Thresholds & Cooldowns
CONFIDENCE_THRESHOLD = 0.45
ALERT_COOLDOWN_SECONDS = 10.0  # Time between email alerts & automatic screenshots
VIDEO_POST_RECORD_TIME = 5.0   # Buffer seconds to keep recording after intruder leaves zone

# Email Notification Settings
EMAIL_ALERTS_ENABLED = False    # Set to True once credentials are configured
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_security_alert@gmail.com"
SENDER_PASSWORD = "your_app_password_here"  # Use Gmail App Password
RECIPIENT_EMAIL = "keerthanashivannagowda@gmail.com"

# Camera Settings
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
CAMERA_INDEX = 0
