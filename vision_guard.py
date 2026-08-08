import cv2
import time
from collections import Counter
from ultralytics import YOLO

import config
from logger import IncidentLogger
from mailer import EmailAlertManager
from recorder import EvidenceManager
from dashboard import DashboardUI

# ==========================================
# VisionGuard AI v4.0 - Main Application
# ==========================================

def main():
    print("====================================")
    print("  VisionGuard AI v4.0 Monitoring")
    print("====================================")

    # Load YOLOv8 Model
    print("[INIT] Loading YOLOv8 model...")
    model = YOLO("yolov8n.pt")

    # Initialize Modules
    logger = IncidentLogger()
    mailer = EmailAlertManager()
    recorder = EvidenceManager()
    dashboard = DashboardUI()

    # Open Webcam Stream
    cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("[WARN] Failed to open camera with CAP_DSHOW, falling back to default backend...")
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        if not cap.isOpened():
            print("[ERROR] Cannot access webcam. Please check camera connection.")
            return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    # State Variables
    authorized_mode = False
    zone_active = True
    alert_count = 0
    previous_time = time.time()

    print("[SYSTEM ONLINE] Monitoring started. Press 'q' to exit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("[WARN] Empty frame captured from camera.")
            break

        # Run YOLO Object Detection
        results = model(frame, conf=config.CONFIDENCE_THRESHOLD, verbose=False)
        display_frame = results[0].plot()

        unauthorized_detected = False
        intruder_count = 0
        object_counts = Counter()

        # Parse Detections
        for box in results[0].boxes:
            class_id = int(box.cls[0])
            class_name = model.names[class_id]
            object_counts[class_name] += 1

            # Get Bounding Box Coordinates
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            center_x = (x1 + x2) // 2
            center_y = (y1 + y2) // 2

            # Draw Centroid Marker
            cv2.circle(display_frame, (center_x, center_y), 4, (255, 0, 255), -1)

            # Check Restricted Zone Intrusion for Persons
            if class_name == "person" and zone_active:
                if (config.ZONE_X1 <= center_x <= config.ZONE_X2 and 
                    config.ZONE_Y1 <= center_y <= config.ZONE_Y2):
                    intruder_count += 1
                    if not authorized_mode:
                        unauthorized_detected = True

        # Process Intrusion Alert, Evidence & Email Dispatch
        if unauthorized_detected:
            # Check Cooldown
            if recorder.should_trigger_cooldown():
                alert_count += 1
                screenshot_path = recorder.capture_screenshot(frame, is_manual=False)
                
                # Send Email Alert (Async Background Thread)
                objects_summary = ", ".join([f"{k}:{v}" for k, v in object_counts.items()])
                mailer.send_alert(screenshot_path, intruder_count, objects_summary)

                # Log Incident to CSV
                logger.log_incident(
                    event_type="UNAUTHORIZED INTRUSION",
                    status="ALERT",
                    intruder_count=intruder_count,
                    objects_detected=object_counts,
                    screenshot_path=screenshot_path,
                    video_path=recorder.current_video_path,
                    email_sent=mailer.enabled
                )

        # Update Video Recording State
        recorder.update_recording(frame, unauthorized_detected)

        # Calculate FPS
        current_time = time.time()
        fps = 1.0 / (current_time - previous_time) if (current_time - previous_time) > 0 else 0
        previous_time = current_time

        # Render Dashboard HUD Overlay
        output_frame = dashboard.draw_dashboard(
            frame=display_frame,
            fps=fps,
            object_counts=object_counts,
            unauthorized_detected=unauthorized_detected,
            authorized_mode=authorized_mode,
            zone_active=zone_active,
            email_enabled=mailer.enabled,
            alert_count=alert_count,
            is_recording=recorder.is_recording
        )

        # Show Output Stream
        cv2.imshow("VisionGuard AI v4.0 - Restricted Zone Monitor", output_frame)

        # Keypress Handler
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # ESC or 'q'
            print("[SHUTDOWN] Terminating VisionGuard AI...")
            break
        elif key == ord('s'):
            # Save Manual Screenshot
            recorder.capture_screenshot(frame, is_manual=True)
        elif key == ord('a'):
            # Toggle Authorized Person Mode
            authorized_mode = not authorized_mode
            status = "ENABLED" if authorized_mode else "DISABLED"
            print(f"[HOTKEY] Authorized Person Override Mode: {status}")
        elif key == ord('e'):
            # Toggle Email Alerts
            state = mailer.toggle_email()
            print(f"[HOTKEY] Email Alerts: {'ENABLED' if state else 'DISABLED'}")
        elif key == ord('z'):
            # Toggle Restricted Zone
            zone_active = not zone_active
            print(f"[HOTKEY] Restricted Zone Monitoring: {'ACTIVE' if zone_active else 'DEACTIVATED'}")
        elif key == ord('r'):
            # Reset Alert Count
            alert_count = 0
            print("[HOTKEY] Alert counter reset.")

    # Finalize Video Recording & Cleanup
    recorder.stop_recording()
    cap.release()
    cv2.destroyAllWindows()
    print("[SYSTEM OFFLINE] VisionGuard AI shutdown complete.")

if __name__ == "__main__":
    main()
