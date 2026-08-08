import cv2
import numpy as np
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
# VisionGuard AI v5.0 - Professional System
# ==========================================

print("====================================")
print(" VisionGuard AI v5.0 - Admin Suite")
print("====================================")

# ==========================================
# Admin & Email Configuration
# ==========================================

ADMIN_NAME = "Keerthana"
RECIPIENT_EMAIL = "keerthanashivannagowda@gmail.com"
SENDER_EMAIL = "keerthanashivannagowda@gmail.com"
SENDER_PASSWORD = "spdl nwxz lemw facf"  # App Password
ENABLE_EMAIL_ALERTS = True

COOLDOWN_SECONDS = 10
last_alert_time = 0

# Project directories
os.makedirs("screenshots", exist_ok=True)
os.makedirs("recordings", exist_ok=True)
os.makedirs("logs", exist_ok=True)

ADMIN_FACE_PATH = "admin_face.jpg"

# ==========================================
# Async Email Alert Sender
# ==========================================

def send_email_alert_async(image_path, timestamp_str):
    if not ENABLE_EMAIL_ALERTS:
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
        except Exception as e:
            print(f"[EMAIL ERROR] Failed to send email alert: {e}")

    threading.Thread(target=send_thread, daemon=True).start()

# ==========================================
# Face Recognition Helper (OpenCV Based)
# ==========================================

# Safely initialize Haar Cascade face detector with fallback
try:
    if hasattr(cv2, 'CascadeClassifier') and hasattr(cv2, 'data'):
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    else:
        face_cascade = None
except Exception as e:
    print(f"[WARN] Haar Cascade not available ({e}). Using YOLO Head Region fallback.")
    face_cascade = None

admin_face_hist = None

def get_face_hist(face_img):
    """Computes HSV Color Histogram for face identification."""
    if face_img is None or face_img.size == 0:
        return None
    hsv = cv2.cvtColor(face_img, cv2.COLOR_BGR2HSV)
    hist = cv2.calcHist([hsv], [0, 1], None, [180, 256], [0, 180, 0, 256])
    cv2.normalize(hist, hist, alpha=0, beta=1, norm_type=cv2.NORM_MINMAX)
    return hist

def load_admin_face():
    """Loads saved Admin Keerthana face profile if available."""
    global admin_face_hist
    if os.path.exists(ADMIN_FACE_PATH):
        img = cv2.imread(ADMIN_FACE_PATH)
        if img is not None:
            admin_face_hist = get_face_hist(img)
            print(f"[FACE RECOGNITION] Loaded Admin {ADMIN_NAME} face profile successfully!")

load_admin_face()

def is_admin_face(face_crop):
    """Compares face crop against Admin Keerthana's face profile."""
    global admin_face_hist
    if admin_face_hist is None or face_crop is None or face_crop.size == 0:
        return False
    
    current_hist = get_face_hist(face_crop)
    if current_hist is None:
        return False
    similarity = cv2.compareHist(admin_face_hist, current_hist, cv2.HISTCMP_CORREL)
    return similarity > 0.40  # Matching threshold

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
# Settings & State Variables
# ==========================================

previous_time = time.time()

ZONE_ACTIVE = True
zone_x1 = 350
zone_y1 = 150
zone_x2 = 930
zone_y2 = 620

alert_count = 0

# Manual Recording State
is_manual_recording = False
video_writer = None
current_video_path = ""
recording_start_time = 0

# Toast Notification System
toast_message = ""
toast_time = 0

# ==========================================
# Main Processing Loop
# ==========================================

while True:
    ret, frame = cap.read()
    if not ret:
        print("Failed to grab frame from webcam.")
        break

    # YOLO Detection
    results = model(frame, verbose=False)
    display_frame = results[0].plot()

    unauthorized_detected = False
    admin_detected_in_zone = False
    object_counts = Counter()

    # Detect faces in frame for Face Recognition
    detected_faces = []
    if face_cascade is not None:
        try:
            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            detected_faces = face_cascade.detectMultiScale(gray_frame, 1.2, 4, minSize=(60, 60))
        except Exception:
            detected_faces = []

    # Process YOLO Detections
    for box in results[0].boxes:
        class_id = int(box.cls[0])
        class_name = model.names[class_id]
        object_counts[class_name] += 1

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        # Draw center point
        cv2.circle(display_frame, (center_x, center_y), 4, (255, 0, 255), -1)

        # Check Person inside Restricted Zone
        if class_name == "person" and ZONE_ACTIVE:
            if zone_x1 <= center_x <= zone_x2 and zone_y1 <= center_y <= zone_y2:
                
                # Perform Face/Head Verification for this person
                is_authorized_admin = False
                
                # Method A: Try Haar cascade face crop
                if len(detected_faces) > 0:
                    for (fx, fy, fw, fh) in detected_faces:
                        f_cx, f_cy = fx + fw // 2, fy + fh // 2
                        if x1 <= f_cx <= x2 and y1 <= f_cy <= y2:
                            face_crop = frame[fy:fy+fh, fx:fx+fw]
                            if is_admin_face(face_crop):
                                is_authorized_admin = True
                                cv2.rectangle(display_frame, (fx, fy), (fx+fw, fy+fh), (255, 255, 0), 2)
                                cv2.putText(display_frame, f"AUTH: {ADMIN_NAME.upper()}", (fx, fy - 10),
                                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                                break
                
                # Method B: Fallback to YOLO person head crop (upper 35% of bounding box)
                if not is_authorized_admin:
                    head_h = max(20, int((y2 - y1) * 0.35))
                    head_crop = frame[y1:y1+head_h, x1:x2]
                    if is_admin_face(head_crop):
                        is_authorized_admin = True
                        cv2.rectangle(display_frame, (x1, y1), (x2, y1+head_h), (255, 255, 0), 2)
                        cv2.putText(display_frame, f"AUTH: {ADMIN_NAME.upper()}", (x1, y1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

                if is_authorized_admin:
                    admin_detected_in_zone = True
                else:
                    unauthorized_detected = True

    # If Admin Keerthana is present, cancel intruder alert!
    if admin_detected_in_zone:
        unauthorized_detected = False

    # ==========================================
    # Intrusion Alert & Email Trigger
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
            toast_message = f"📸 AUTO ALERT SCREENSHOT SAVED"
            toast_time = current_time_sec
            print(f"[ALERT] 📸 Screenshot saved: {screenshot_filename}")

            # Send Email Alert to Admin Keerthana
            send_email_alert_async(screenshot_filename, timestamp_full)

    # ==========================================
    # Manual Video Recording Writer logic
    # ==========================================
    if is_manual_recording:
        if video_writer is None:
            rec_filename = f"recordings/manual_{now.strftime('%Y%m%d_%H%M%S')}.avi"
            current_video_path = rec_filename
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            video_writer = cv2.VideoWriter(rec_filename, fourcc, 20.0, (1280, 720))
            recording_start_time = current_time_sec
            print(f"[RECORDING STARTED] {rec_filename}")
        video_writer.write(display_frame)

    # ======================================
    # Professional HUD Header (Dark Glassmorphism)
    # ======================================
    cv2.rectangle(display_frame, (0, 0), (1280, 85), (20, 20, 20), -1)
    cv2.line(display_frame, (0, 85), (1280, 85), (0, 255, 255), 2)

    cv2.putText(
        display_frame,
        f"VISIONGUARD AI v5.0 | ADMIN: {ADMIN_NAME.upper()}",
        (20, 38),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    # Camera & Recording Badge
    if is_manual_recording:
        rec_duration = int(current_time_sec - recording_start_time)
        status_str = f"REC 🔴 ({rec_duration}s)"
        status_col = (0, 0, 255)
    else:
        status_str = "ONLINE 🟢"
        status_col = (0, 255, 0)

    cv2.putText(display_frame, f"Cam: {status_str}", (20, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_col, 2)

    # Date & Time
    cv2.putText(display_frame, f"Date: {date_str}", (520, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 1)
    cv2.putText(display_frame, f"Time: {time_str}", (520, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (220, 220, 220), 1)

    # FPS & Alerts Count
    fps = 1 / (current_time_sec - previous_time) if (current_time_sec - previous_time) > 0 else 0
    previous_time = current_time_sec
    cv2.putText(display_frame, f"FPS: {int(fps)}", (1080, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    cv2.putText(display_frame, f"ALERTS: {alert_count}", (1080, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255) if alert_count > 0 else (0, 255, 0), 2)

    # ======================================
    # Live Object Counter Overlay (Left Panel)
    # ======================================
    cv2.rectangle(display_frame, (15, 100), (250, 240), (25, 25, 25), -1)
    cv2.rectangle(display_frame, (15, 100), (250, 240), (70, 70, 70), 1)

    cv2.putText(display_frame, "OBJECT COUNTER", (25, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.line(display_frame, (25, 132), (240, 132), (100, 100, 100), 1)

    y_offset = 158
    if not object_counts:
        cv2.putText(display_frame, "No objects in frame", (25, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1)
    else:
        for name, count in sorted(object_counts.items()):
            cv2.putText(display_frame, f"• {name.capitalize()} : {count}", (25, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 0) if name == "person" else (200, 200, 200), 2 if name == "person" else 1)
            y_offset += 24

    # Face Recognition Status Panel (Right Panel)
    cv2.rectangle(display_frame, (1030, 100), (1265, 180), (25, 25, 25), -1)
    cv2.rectangle(display_frame, (1030, 100), (1265, 180), (70, 70, 70), 1)
    cv2.putText(display_frame, "FACE VERIFICATION", (1040, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 2)
    cv2.line(display_frame, (1040, 132), (1255, 132), (100, 100, 100), 1)

    if admin_face_hist is None:
        face_status = "No Profile (Press 'A')"
        face_color = (0, 165, 255)
    elif admin_detected_in_zone:
        face_status = f"AUTH: {ADMIN_NAME.upper()}"
        face_color = (255, 255, 0)
    else:
        face_status = "Profile Loaded"
        face_color = (0, 255, 0)

    cv2.putText(display_frame, face_status, (1040, 160), cv2.FONT_HERSHEY_SIMPLEX, 0.5, face_color, 2)

    # ==========================================
    # Restricted Zone Box & Overlay
    # ==========================================
    if admin_detected_in_zone:
        zone_color = (255, 255, 0)  # Cyan for Authorized Admin
        zone_text = f"🛡️ RESTRICTED ZONE - AUTHORIZED ACCESS: ADMIN {ADMIN_NAME.upper()}"
    elif unauthorized_detected:
        zone_color = (0, 0, 255)    # Red for Intrusion
        zone_text = f"🚨 WARNING: INTRUSION DETECTED! EMAIL SENT TO ADMIN {ADMIN_NAME.upper()}"
    else:
        zone_color = (0, 255, 0)    # Green for Secure
        zone_text = "RESTRICTED ZONE (SECURE)"

    cv2.rectangle(display_frame, (zone_x1, zone_y1), (zone_x2, zone_y2), zone_color, 3)
    cv2.putText(display_frame, zone_text, (zone_x1 + 10, zone_y1 - 12), cv2.FONT_HERSHEY_SIMPLEX, 0.65, zone_color, 2)

    # Toast Notifications
    if current_time_sec - toast_time < 3.0:
        cv2.rectangle(display_frame, (390, 625), (890, 665), (0, 0, 0), -1)
        cv2.rectangle(display_frame, (390, 625), (890, 665), (0, 255, 255), 2)
        cv2.putText(display_frame, toast_message, (410, 652), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 255), 2)

    # ==========================================
    # Bottom Status Bar & Hotkey Legend
    # ==========================================
    cv2.rectangle(display_frame, (0, 680), (1280, 720), (20, 20, 20), -1)
    cv2.line(display_frame, (0, 680), (1280, 680), (60, 60, 60), 1)

    if admin_detected_in_zone:
        status_msg = f"STATUS : 🛡️ AUTHORIZED ACCESS BY ADMIN {ADMIN_NAME.upper()}"
        status_col = (255, 255, 0)
    elif unauthorized_detected:
        status_msg = f"STATUS : 🚨 UNAUTHORIZED INTRUSION - ALERT DISPATCHED"
        status_col = (0, 0, 255)
    else:
        status_msg = "STATUS : 🟢 SECURE MONITORING ACTIVE"
        status_col = (0, 255, 0)

    cv2.putText(display_frame, status_msg, (20, 708), cv2.FONT_HERSHEY_SIMPLEX, 0.6, status_col, 2)

    hotkeys_str = "[S] Manual Screenshot  |  [R] Toggle Recording  |  [A] Register Admin Face  |  [Q] Quit"
    cv2.putText(display_frame, hotkeys_str, (560, 708), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)

    # ======================================
    # Show Output Window
    # ======================================
    cv2.imshow("VisionGuard AI v5.0 - Professional Security Suite", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q") or key == 27:
        print("[SHUTDOWN] Exiting VisionGuard AI...")
        break
    elif key == ord("s"):
        # Manual Screenshot
        manual_filename = f"screenshots/manual_{now.strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(manual_filename, display_frame)
        toast_message = "📸 MANUAL SCREENSHOT SAVED!"
        toast_time = current_time_sec
        print(f"[MANUAL ACTION] Screenshot saved to {manual_filename}")
    elif key == ord("r"):
        # Toggle Video Recording
        if is_manual_recording:
            is_manual_recording = False
            if video_writer is not None:
                video_writer.release()
                video_writer = None
            toast_message = "🔴 VIDEO RECORDING STOPPED & SAVED"
            toast_time = current_time_sec
            print(f"[MANUAL ACTION] Recording stopped: {current_video_path}")
        else:
            is_manual_recording = True
            toast_message = "🔴 VIDEO RECORDING STARTED"
            toast_time = current_time_sec
    elif key == ord("a"):
        # Register Admin Keerthana's Face Live
        registered = False
        if len(detected_faces) > 0:
            fx, fy, fw, fh = detected_faces[0]
            face_crop = frame[fy:fy+fh, fx:fx+fw]
            if face_crop.size > 0:
                cv2.imwrite(ADMIN_FACE_PATH, face_crop)
                admin_face_hist = get_face_hist(face_crop)
                registered = True

        if not registered:
            # Fallback to YOLO person head crop
            for box in results[0].boxes:
                class_id = int(box.cls[0])
                if model.names[class_id] == "person":
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    head_h = max(20, int((y2 - y1) * 0.35))
                    face_crop = frame[y1:y1+head_h, x1:x2]
                    if face_crop.size > 0:
                        cv2.imwrite(ADMIN_FACE_PATH, face_crop)
                        admin_face_hist = get_face_hist(face_crop)
                        registered = True
                        break

        if registered:
            toast_message = f"👤 ADMIN {ADMIN_NAME.upper()} FACE REGISTERED!"
            toast_time = current_time_sec
            print(f"[FACE REGISTRATION] Admin {ADMIN_NAME} face saved to {ADMIN_FACE_PATH}!")
        else:
            toast_message = "⚠ STAND IN FRONT OF CAMERA TO REGISTER FACE"
            toast_time = current_time_sec
            print("[FACE REGISTRATION WARN] Stand in front of camera so person/face is visible.")

# ==========================================
# Cleanup
# ==========================================
if video_writer is not None:
    video_writer.release()

cap.release()
cv2.destroyAllWindows()
print("[SYSTEM OFFLINE] VisionGuard AI shutdown complete.")
