import cv2
from ultralytics import YOLO
from datetime import datetime
from collections import Counter
import os
import csv
import time

# ======================================================
# VisionGuard AI v2.0
# Intelligent Restricted Zone Monitoring System
# ======================================================

# ======================================================
# LOAD YOLO MODEL
# ======================================================
model = YOLO("yolov8n.pt")

# ======================================================
# OPEN CAMERA
# ======================================================
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

if not cap.isOpened():
    print("❌ Cannot open webcam")
    exit()

# ======================================================
# CAMERA SETTINGS
# ======================================================
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
cap.set(cv2.CAP_PROP_FPS, 30)

# ======================================================
# CREATE PROJECT FOLDERS
# ======================================================
os.makedirs("screenshots", exist_ok=True)
os.makedirs("recordings", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# ======================================================
# DETECTION LOG
# ======================================================
log_file = "logs/detection_log.csv"

if not os.path.exists(log_file):

    with open(log_file, "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Date",
            "Time",
            "Object",
            "Confidence"
        ])

# ======================================================
# VIDEO VARIABLES
# ======================================================
recording = False
video_writer = None
# Automatic recording flag
auto_recording = False

frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

video_fps = 20

# ======================================================
# FPS VARIABLES
# ======================================================
previous_time = time.time()

# ======================================================
# SETTINGS
# ======================================================
ZONE_ACTIVE = True

AUTO_SCREENSHOT = True

AUTO_RECORD = True

AUTO_EMAIL = False

ALERT_COOLDOWN = 60

# ======================================================
# RESTRICTED ZONE
# ======================================================
zone_x1 = 350
zone_y1 = 150

zone_x2 = 930
zone_y2 = 620

# ======================================================
# ALERT VARIABLES
# ======================================================
alert_count = 0

last_alert_time = 0
# ======================================================
# AUTO SCREENSHOT VARIABLES
# ======================================================
last_screenshot_time = 0

status_text = "Monitoring"

status_color = (0, 255, 0)

camera_status = "ONLINE"
# ==========================================
# RESTRICTED ZONE VARIABLES
# ==========================================
unauthorized_detected = False

zone_color = (0, 255, 0)

warning_text = ""

warning_color = (0, 255, 0)
# ======================================================
# CONSOLE
# ======================================================
print("===================================================")
print(" VisionGuard AI v2.0 Started Successfully")
print("===================================================")
print(" S  -> Screenshot")
print(" R  -> Start / Stop Recording")
print(" Q  -> Quit")
print("===================================================")

# ======================================================
# MAIN LOOP
# ======================================================
while True:

    ret, frame = cap.read()

    if not ret:
        print("⚠ Camera Frame Lost")
        continue

    # ==================================================
    # YOLO DETECTION
    # ==================================================
    results = model(frame, verbose=False)

    display_frame = results[0].plot()

    # ==========================================
    # RESET ALERT VARIABLES
    # ==========================================
    unauthorized_detected = False

    zone_color = (0, 255, 0)

    warning_text = ""

    warning_color = (0, 255, 0)

    # ==================================================
    # OBJECT COUNTER
    # ==================================================
    object_counts = Counter()

    for box in results[0].boxes:

        class_id = int(box.cls[0])

        class_name = model.names[class_id]

        confidence = float(box.conf[0])
        # ==========================================
        # GET BOUNDING BOX
        # ==========================================
        x1, y1, x2, y2 = map(int, box.xyxy[0])

        center_x = (x1 + x2) // 2

        center_y = (y1 + y2) // 2

        # Draw Center Point
        cv2.circle(
            display_frame,
            (center_x, center_y),
            5,
            (255, 0, 255),
            -1
        )

        object_counts[class_name] += 1

        # ==========================================
        # PERSON INSIDE RESTRICTED ZONE
        # ==========================================
        if class_name == "person":

            if (
                zone_x1 <= center_x <= zone_x2
                and
                zone_y1 <= center_y <= zone_y2
            ):

                unauthorized_detected = True
    if (
        zone_x1 <= center_x <= zone_x2
        and
        zone_y1 <= center_y <= zone_y2
    ):

        unauthorized_detected = True

        zone_color = (0, 0, 255)

        warning_text = "UNAUTHORIZED ENTRY"

        warning_color = (0, 0, 255)
                # Save Detection Log
        with open(log_file, "a", newline="") as file:

            writer = csv.writer(file)

            writer.writerow([
                datetime.now().strftime("%d-%m-%Y"),
                datetime.now().strftime("%I:%M:%S %p"),
                class_name,
                f"{confidence:.2f}"
            ])

    # ==================================================
    # DASHBOARD HEADER
    # ==================================================
    cv2.rectangle(
        display_frame,
        (0, 0),
        (1280, 100),
        (40, 40, 40),
        -1
    )

    # Project Title
    cv2.putText(
        display_frame,
        "VisionGuard AI v2.0",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 255),
        3
    )

    # Camera Status
    cv2.putText(
        display_frame,
        f"Camera : {camera_status}",
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )

    # Recording Status
    record_text = "ON" if recording else "OFF"
    record_color = (0, 0, 255) if recording else (0, 255, 0)

    cv2.putText(
        display_frame,
        f"Recording : {record_text}",
        (320, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        record_color,
        2
    )

    # Zone Status
    zone_status = "ACTIVE" if ZONE_ACTIVE else "OFF"

    cv2.putText(
        display_frame,
        f"Zone : {zone_status}",
        (620, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    # Alert Counter
    cv2.putText(
        display_frame,
        f"Alerts : {alert_count}",
        (930, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 165, 255),
        2
    )

    # ==================================================
    # DATE & TIME
    # ==================================================
    now = datetime.now()

    current_date = now.strftime("%d-%m-%Y")
    current_time = now.strftime("%I:%M:%S %p")

    cv2.rectangle(
        display_frame,
        (5, 110),
        (360, 190),
        (0, 0, 0),
        -1
    )

    cv2.putText(
        display_frame,
        f"Date : {current_date}",
        (15, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        display_frame,
        f"Time : {current_time}",
        (15, 175),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    # ==================================================
    # FPS COUNTER
    # ==================================================
    current = time.time()

    fps = 1 / (current - previous_time)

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

    # ==================================================
    # OBJECT COUNTER PANEL
    # ==================================================
    y_position = 230

    cv2.putText(
        display_frame,
        "Objects Detected",
        (20, y_position),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )

    y_position += 35

    for name, count in sorted(object_counts.items()):

        cv2.putText(
            display_frame,
            f"{name} : {count}",
            (20, y_position),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (0, 255, 0),
            2
        )

        y_position += 30
      # ==================================================
# RESTRICTED ZONE
# ==================================================
if ZONE_ACTIVE:

    # Check if a person is inside the zone
    if unauthorized_detected:

        current_time_seconds = time.time()

        if current_time_seconds - last_alert_time > ALERT_COOLDOWN:

            alert_count += 1
            last_alert_time = current_time_seconds

            # ==========================================
            # AUTO RECORDING
            # ==========================================
            if AUTO_RECORD and not recording:

                filename = datetime.now().strftime(
                    "Unauthorized_%Y-%m-%d_%H-%M-%S.avi"
                )

                filepath = os.path.join(
                    "recordings",
                    filename
                )

                fourcc = cv2.VideoWriter_fourcc(*"XVID")

                video_writer = cv2.VideoWriter(
                    filepath,
                    fourcc,
                    video_fps,
                    (frame_width, frame_height)
                )

                if video_writer.isOpened():

                    recording = True
                    auto_recording = True

                    print("🎥 Automatic Recording Started")
    filepath = os.path.join(
        "recordings",
        filename
    )

    fourcc = cv2.VideoWriter_fourcc(*"XVID")

    video_writer = cv2.VideoWriter(
        filepath,
        fourcc,
        video_fps,
        (frame_width, frame_height)
    )

    if video_writer.isOpened():

        recording = True
        auto_recording = True

        print("🎥 Automatic Recording Started")

        alert_count += 1

        last_alert_time = current_time_seconds

        # ==========================================
        # AUTO SCREENSHOT
        # ==========================================
        if AUTO_SCREENSHOT:

            filename = datetime.now().strftime(
                "Unauthorized_%Y-%m-%d_%H-%M-%S.jpg"
            )

            filepath = os.path.join(
                "screenshots",
                filename
            )

      # ==========================================
# ZONE COLOR & STATUS
# ==========================================
if unauthorized_detected:

    zone_color = (0, 0, 255)
    zone_text = "⚠ RESTRICTED ZONE"

else:

    zone_color = (0, 255, 0)
    zone_text = "RESTRICTED ZONE"

# ==========================================
# DRAW RESTRICTED ZONE
# ==========================================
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
)   # ==================================================
    # RESTRICTED ZONE
    # ==================================================
     if ZONE_ACTIVE:

        # Change zone color
        if unauthorized_detected:
            zone_color = (0, 0, 255)
            zone_text = "⚠ RESTRICTED ZONE"
        else:
            zone_color = (0, 255, 0)
            zone_text = "RESTRICTED ZONE"

        # Draw Zone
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
        # Zone Title
        cv2.putText(
            display_frame,
            zone_text,
            (zone_x1 + 10, zone_y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            zone_color,
            2
        )

    # ==================================================
    # BOTTOM STATUS BAR
    # ==================================================
    cv2.rectangle(
        display_frame,
        (0, 680),
        (1280, 720),
        (40, 40, 40),
        -1
    )

    # Status
    if unauthorized_detected:
        status_text = "UNAUTHORIZED ENTRY"
        status_color = (0, 0, 255)
    else:
        status_text = "Monitoring"
        status_color = (0, 255, 0)

    cv2.putText(
        display_frame,
        f"STATUS : {status_text}",
        (20, 708),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        status_color,
        2
    )

    # ==================================================
    # REC INDICATOR
    # ==================================================
    if recording:

        cv2.circle(
            display_frame,
            (1180, 40),
            10,
            (0, 0, 255),
            -1
        )

        cv2.putText(
            display_frame,
            "REC",
            (1200, 47),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )
           

        cv2.putText(
            display_frame,
            "REC",
            (1200, 47),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

    # ==================================================
    # SHOW CAMERA
    # ==================================================
    cv2.imshow(
    "VisionGuard AI v2.0",
    display_frame
)

# ==================================================
# SAVE FRAME WHILE RECORDING
# ==================================================
if recording and video_writer is not None:

    frame_to_save = cv2.resize(
        display_frame,
        (frame_width, frame_height)
    )

    video_writer.write(frame_to_save)

# ==================================================
# KEYBOARD
# ==================================================
key = cv2.waitKey(1) & 0xFF

    # ==================================================
    # SAVE FRAME IF RECORDING
    # ==================================================
    if recording and video_writer is not None:

        frame_to_save = cv2.resize(
            display_frame,
            (frame_width, frame_height)
        )

        video_writer.write(frame_to_save)

    # ==================================================
    # KEYBOARD
    # ==================================================
    key = cv2.waitKey(1) & 0xFF
        # ==================================================
    # SCREENSHOT
    # ==================================================
    if key == ord("s"):

        filename = datetime.now().strftime(
            "screenshot_%Y-%m-%d_%H-%M-%S.jpg"
        )

        filepath = os.path.join(
            "screenshots",
            filename
        )

        if cv2.imwrite(filepath, display_frame):

            print(f"✅ Screenshot Saved : {filepath}")

        else:

            print("❌ Screenshot Failed")


    # ==================================================
    # START / STOP RECORDING
    # ==================================================
    if key == ord("r"):

        if not recording:

            filename = datetime.now().strftime(
                "recording_%Y-%m-%d_%H-%M-%S.avi"
            )

            filepath = os.path.join(
                "recordings",
                filename
            )

            fourcc = cv2.VideoWriter_fourcc(*"XVID")

            video_writer = cv2.VideoWriter(
                filepath,
                fourcc,
                video_fps,
                (frame_width, frame_height)
            )

            if video_writer.isOpened():

                recording = True

                print("🎥 Recording Started")

            else:

                print("❌ Unable to Start Recording")

        else:

            recording = False

            if video_writer is not None:

                video_writer.release()

                video_writer = None

            print("✅ Recording Saved")


    # ==================================================
    # QUIT
    # ==================================================
    if key == ord("q"):
        break


# ======================================================
# CLEANUP
# ======================================================
if video_writer is not None:
    video_writer.release()

cap.release()

cv2.destroyAllWindows()

print("========================================")
print(" VisionGuard AI Closed Successfully")
print("========================================")
