import cv2
from ultralytics import YOLO
from datetime import datetime
from collections import Counter
import time
import os

# ==========================================
# VisionGuard AI v3.0
# ==========================================

print("====================================")
print(" VisionGuard AI v3.0")
print("====================================")

# ==========================================
# Load YOLO Model
# ==========================================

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
        "VisionGuard AI v3.0",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 255),
        3
    )

    cv2.putText(
        display_frame,
        "Camera : ONLINE",
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    # ======================================
    # Date & Time
    # ======================================
    now = datetime.now()
    date = now.strftime("%d-%m-%Y")
    current_time = now.strftime("%I:%M:%S %p")

    cv2.putText(
        display_frame,
        f"Date : {date}",
        (300, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        display_frame,
        f"Time : {current_time}",
        (300, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # ======================================
    # FPS
    # ======================================
    current = time.time()
    fps = 1 / (current - previous_time) if (current - previous_time) > 0 else 0
    previous_time = current

    cv2.putText(
        display_frame,
        f"FPS : {int(fps)}",
        (1080, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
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
        0.8,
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
        zone_text = "WARNING: RESTRICTED ZONE"
    else:
        zone_color = (0, 255, 0)
        zone_text = "RESTRICTED ZONE"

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
        0.8,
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
        status = "UNAUTHORIZED ENTRY"
        color = (0, 0, 255)
    else:
        status = "Monitoring"
        color = (0, 255, 0)

    cv2.putText(
        display_frame,
        f"STATUS : {status}",
        (20, 708),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        color,
        2
    )

    # ======================================
    # Show Window
    # ======================================
    cv2.imshow("VisionGuard AI v3.0", display_frame)

    key = cv2.waitKey(1) & 0xFF
    if key == ord("q"):
        break

# ==========================================
# Cleanup
# ==========================================
cap.release()
cv2.destroyAllWindows()