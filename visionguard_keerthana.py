import cv2
from ultralytics import YOLO
from datetime import datetime
from collections import Counter
import time
import os
import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage

# ==========================================
# VisionGuard AI v3.5 - Admin Alert System
# ==========================================

print("====================================")
print(" VisionGuard AI v3.5 - Admin Alert System")
print("====================================")

# ==========================================
# Admin & Email Configuration
# ==========================================

ADMIN_NAME = "Keerthana"
RECIPIENT_EMAIL = "keerthanashivannagowda@gmail.com"

# ⚠️ SENDER GMAIL CREDENTIALS
# Note: Generate a 16-character App Password from Google Account Security settings
SENDER_EMAIL = "keerthanashivannagowda@gmail.com"
      # <-- Enter your Gmail here
SENDER_PASSWORD = "spdl nwxz lemw facf"    # <-- Enter your 16-character Gmail App Password here
ENABLE_EMAIL_ALERTS = True                       # Set to True after entering your credentials above

COOLDOWN_SECONDS = 10  # Seconds between email alerts & screenshots to prevent spamming
last_alert_time = 0

# ==========================================
# Async Email Alert Function (Non-Blocking)
# ==========================================

def send_email_alert_async(image_path, timestamp_str):
    """Sends an email alert with attached screenshot in a background thread to prevent UI freezing."""
    if not ENABLE_EMAIL_ALERTS:
        print("[EMAIL SKIPPED] Set ENABLE_EMAIL_ALERTS = True after configuring SENDER_EMAIL & SENDER_PASSWORD.")
        return

    def send_thread():
        try:
            msg = MIMEMultipart()
            msg['Subject'] = f"🚨 SECURITY ALERT: Unauthorized Intrusion Detected! (Admin {ADMIN_NAME})"
            msg['From'] = SENDER_EMAIL
            msg['To'] = RECIPIENT_EMAIL

            body = f"""
            <h2>🚨 VisionGuard AI - Security Alert</h2>
            <p>Attention <b>Admin {ADMIN_NAME}</b>,</p>
            <p><span style="color:red; font-size:16px;"><b>⚠ UNAUTHORIZED PERSON ENTERED THE RESTRICTED ZONE!</b></span></p>
            <ul>
                <li><b>Admin Notified:</b> {ADMIN_NAME}</li>
                <li><b>Timestamp:</b> {timestamp_str}</li>
                <li><b>Recipient Email:</b> {RECIPIENT_EMAIL}</li>
            </ul>
            <p>The evidence screenshot captured at the moment of intrusion is attached below.</p>
            <hr>
            <p><i>VisionGuard AI Automated Surveillance System</i></p>
            """
            msg.attach(MIMEText(body, 'html'))

            if os.path.exists(image_path):
                with open(image_path, 'rb') as f:
                    img_data = f.read()
                    image = MIMEImage(img_data, name=os.path.basename(image_path))
                    msg.attach(image)

            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            clean_password = SENDER_PASSWORD.replace(" ", "").strip()
            server.login(SENDER_EMAIL.strip(), clean_password)
            server.send_message(msg)
            server.quit()
            print(f"[EMAIL SUCCESS] 📧 Alert email successfully sent to Admin {ADMIN_NAME} ({RECIPIENT_EMAIL})!")
        except smtplib.SMTPAuthenticationError:
            print("[EMAIL ERROR] ❌ Gmail Login Failed (BadCredentials):")
            print("  1. Make sure SENDER_EMAIL is your exact Gmail address.")
            print("  2. Do NOT use your normal Gmail password. You MUST use a 16-character 'App Password'.")
            print("  3. Enable 2-Step Verification at https://myaccount.google.com/security first.")
            print("  4. Generate App Password at https://myaccount.google.com/apppasswords")
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send email alert: {e}")

    threading.Thread(target=send_thread, daemon=True).start()

# ==========================================
# Load YOLO Model
# ==========================================

print("[INIT] Loading YOLOv8 model...")
model = YOLO("yolov8n.pt")

# ==========================================
# Open Webcam
# ==========================================

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("Cannot open webcam with CAP_DSHOW, falling back to default backend...")
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open webcam")
        exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# ==========================================
# Create Project Folders
# ==========================================

os.makedirs("screenshots", exist_ok=True)
os.makedirs("recordings", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# ==========================================
# Settings & Variables
# ==========================================

previous_time = time.time()

ZONE_ACTIVE = True
zone_x1 = 350
zone_y1 = 150
zone_x2 = 930
zone_y2 = 620

alert_count = 0

# ==========================================
# Main Loop
# ==========================================

while True:
    ret, frame = cap.read()

    if not ret:
        print("Failed to grab frame from webcam.")
        break

    # YOLO Detection
    results = model(frame, verbose=False)
    display_frame = results[0].plot()

    # Reset frame state
    unauthorized_detected = False
    object_counts = Counter()

    # Process detections
    for box in results[0].boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        object_counts[class_name] += 1

        # Get Bounding Box coordinates
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        # Draw center point
        cv2.circle(
            display_frame,
            (center_x, center_y),
            4,
            (255, 0, 255),
            -1
        )

        # Check if person entered restricted zone
        if class_name == "person" and ZONE_ACTIVE:
            if zone_x1 <= center_x <= zone_x2 and zone_y1 <= center_y <= zone_y2:
                unauthorized_detected = True

    # ==========================================
    # Trigger Evidence Capture & Email Alert
    # ==========================================
    now = datetime.now()
    date_str = now.strftime("%d-%m-%Y")
    time_str = now.strftime("%I:%M:%S %p")
    timestamp_full = now.strftime("%Y-%m-%d %H:%M:%S")

    current_time_sec = time.time()
    if unauthorized_detected:
        if current_time_sec - last_alert_time >= COOLDOWN_SECONDS:
            last_alert_time = current_time_sec
            alert_count += 1
            
            # Save Screenshot Evidence
            screenshot_filename = f"screenshots/alert_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
            cv2.imwrite(screenshot_filename, display_frame)
            print(f"[ALERT] 📸 Screenshot saved: {screenshot_filename}")

            # Send Email Alert to Admin Keerthana
            send_email_alert_async(screenshot_filename, timestamp_full)

    # ======================================
    # Dashboard Header
    # ======================================
    cv2.rectangle(
        display_frame,
        (0, 0),
        (1280, 90),
        (40, 40, 40),
        -1
    )
    cv2.putText(
        display_frame,
        f"VisionGuard AI - Admin: {ADMIN_NAME}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        (0, 255, 255),
        2
    )

    cv2.putText(
        display_frame,
        "Camera : ONLINE",
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 0),
        2
    )

    # ======================================
    # Date & Time
    # ======================================
    cv2.putText(
        display_frame,
        f"Date : {date_str}",
        (450, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    cv2.putText(
        display_frame,
        f"Time : {time_str}",
        (450, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )

    # ======================================
    # FPS
    # ======================================
    fps = 1 / (current_time_sec - previous_time) if (current_time_sec - previous_time) > 0 else 0
    previous_time = current_time_sec

    cv2.putText(
        display_frame,
        f"FPS : {int(fps)}",
        (1080, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 255),
    
        2
    )

    # ======================================
    # Live Object Counter Overlay
    # ======================================
    y = 130
    cv2.putText(
        display_frame,
        "Objects Detected",
        (20, y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 255),
        2
    )

    y += 35
    for name, count in sorted(object_counts.items()):
        cv2.putText(
            display_frame,
            f"{name} : {count}",
            (20, y),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )
        y += 30

    # ==========================================
    # Restricted Zone Overlay
    # ==========================================
    if unauthorized_detected:
        zone_color = (0, 0, 255)
        zone_text = f"🚨 WARNING: INTRUSION! ADMIN {ADMIN_NAME.upper()} NOTIFIED"
    else:
        zone_color = (0, 255, 0)
        zone_text = "RESTRICTED ZONE (SECURE)"

    cv2.rectangle(
        display_frame,
        (zone_x1, zone_y1),
        (zone_x2, zone_y2),
        zone_color,
        3
    )

    cv2.putText(
        display_frame,
        zone_text,
        (zone_x1 + 10, zone_y1 - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        zone_color,
        2
    )

    # ==========================================
    # Bottom Status Bar
    # ==========================================
    cv2.rectangle(
        display_frame,
        (0, 680),
        (1280, 720),
        (40, 40, 40),
        -1
    )

    if unauthorized_detected:
        status = f"🚨 UNAUTHORIZED ENTRY - EMAIL SENT TO {RECIPIENT_EMAIL}"
        color = (0, 0, 255)
    else:
        status = "Monitoring Zone - All Systems Secure"
        color = (0, 255, 0)

    cv2.putText(
        display_frame,
        f"STATUS : {status}",
        (20, 708),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        color,
        2
    )

    # ======================================
    # Show Window
    # ======================================
    cv2.imshow("VisionGuard AI v3.5 - Admin Alert System", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

# ==========================================
# Cleanup
# ==========================================
cap.release()
cv2.destroyAllWindows()
