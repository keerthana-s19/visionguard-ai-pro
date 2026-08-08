import cv2
import time
from datetime import datetime
import config

class DashboardUI:
    def __init__(self):
        pass

    def draw_dashboard(
        self,
        frame,
        fps,
        object_counts,
        unauthorized_detected,
        authorized_mode,
        zone_active,
        email_enabled,
        alert_count,
        is_recording
    ):
        """Renders the full VisionGuard AI professional HUD overlay on the video frame."""
        h, w, _ = frame.shape

        # ======================================
        # 1. Top Header Dashboard
        # ======================================
        cv2.rectangle(frame, (0, 0), (w, 85), (25, 25, 25), -1)
        cv2.line(frame, (0, 85), (w, 85), (0, 255, 255), 2)

        # App Title
        cv2.putText(
            frame,
            "VISIONGUARD AI v4.0",
            (20, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (0, 255, 255),
            2,
            cv2.LINE_AA
        )

        # Camera & Recording Status
        cam_status = "REC 🔴" if is_recording else "ONLINE 🟢"
        cam_color = (0, 0, 255) if is_recording else (0, 255, 0)
        cv2.putText(
            frame,
            f"Camera : {cam_status}",
            (20, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            cam_color,
            2,
            cv2.LINE_AA
        )

        # System Date & Time
        now = datetime.now()
        date_str = now.strftime("%d-%b-%Y")
        time_str = now.strftime("%I:%M:%S %p")

        cv2.putText(
            frame,
            f"Date : {date_str}",
            (320, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (220, 220, 220),
            1,
            cv2.LINE_AA
        )
        cv2.putText(
            frame,
            f"Time : {time_str}",
            (320, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            (220, 220, 220),
            1,
            cv2.LINE_AA
        )

        # Stats Summary (Right Header)
        cv2.putText(
            frame,
            f"FPS: {int(fps)}",
            (w - 220, 38),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 255, 255),
            2,
            cv2.LINE_AA
        )

        cv2.putText(
            frame,
            f"ALERTS: {alert_count}",
            (w - 220, 70),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255) if alert_count > 0 else (0, 255, 0),
            2,
            cv2.LINE_AA
        )

        # ======================================
        # 2. Left Side Overlay - Live Object Counter
        # ======================================
        overlay_box_h = 140 + max(0, (len(object_counts) - 2) * 25)
        cv2.rectangle(frame, (15, 100), (250, 100 + overlay_box_h), (20, 20, 20), -1)
        cv2.rectangle(frame, (15, 100), (250, 100 + overlay_box_h), (80, 80, 80), 1)

        cv2.putText(
            frame,
            "OBJECT COUNTER",
            (25, 125),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2,
            cv2.LINE_AA
        )
        cv2.line(frame, (25, 132), (240, 132), (100, 100, 100), 1)

        y_offset = 158
        if not object_counts:
            cv2.putText(
                frame,
                "No objects detected",
                (25, y_offset),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (150, 150, 150),
                1,
                cv2.LINE_AA
            )
        else:
            for obj_name, count in sorted(object_counts.items()):
                cv2.putText(
                    frame,
                    f"• {obj_name.capitalize()} : {count}",
                    (25, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.55,
                    (0, 255, 0) if obj_name == "person" else (200, 200, 200),
                    2 if obj_name == "person" else 1,
                    cv2.LINE_AA
                )
                y_offset += 26

        # ======================================
        # 3. Right Side Overlay - System Toggles
        # ======================================
        cv2.rectangle(frame, (w - 260, 100), (w - 15, 210), (20, 20, 20), -1)
        cv2.rectangle(frame, (w - 260, 100), (w - 15, 210), (80, 80, 80), 1)

        cv2.putText(
            frame,
            "SYSTEM STATUS",
            (w - 250, 125),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 255),
            2,
            cv2.LINE_AA
        )
        cv2.line(frame, (w - 250, 132), (w - 25, 132), (100, 100, 100), 1)

        email_str = "ENABLED" if email_enabled else "DISABLED"
        email_col = (0, 255, 0) if email_enabled else (120, 120, 120)
        cv2.putText(
            frame,
            f"Email Alert: {email_str}",
            (w - 250, 158),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            email_col,
            1,
            cv2.LINE_AA
        )

        auth_str = "AUTHORIZED ON" if authorized_mode else "INTRUSION CHECK"
        auth_col = (255, 200, 0) if authorized_mode else (0, 255, 0)
        cv2.putText(
            frame,
            f"Auth Mode : {auth_str}",
            (w - 250, 185),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            auth_col,
            1,
            cv2.LINE_AA
        )

        # ======================================
        # 4. Restricted Zone Drawing
        # ======================================
        if zone_active:
            if unauthorized_detected:
                zone_color = (0, 0, 255)
                zone_text = "🚨 RESTRICTED ZONE - INTRUSION DETECTED"
            elif authorized_mode:
                zone_color = (255, 200, 0)
                zone_text = "RESTRICTED ZONE (AUTHORIZED ENTRY)"
            else:
                zone_color = (0, 255, 0)
                zone_text = "RESTRICTED ZONE (SECURE)"

            cv2.rectangle(
                frame,
                (config.ZONE_X1, config.ZONE_Y1),
                (config.ZONE_X2, config.ZONE_Y2),
                zone_color,
                3
            )

            # Corner Accent Markers
            cl = 20
            # Top-Left
            cv2.line(frame, (config.ZONE_X1, config.ZONE_Y1), (config.ZONE_X1 + cl, config.ZONE_Y1), zone_color, 5)
            cv2.line(frame, (config.ZONE_X1, config.ZONE_Y1), (config.ZONE_X1, config.ZONE_Y1 + cl), zone_color, 5)
            # Top-Right
            cv2.line(frame, (config.ZONE_X2, config.ZONE_Y1), (config.ZONE_X2 - cl, config.ZONE_Y1), zone_color, 5)
            cv2.line(frame, (config.ZONE_X2, config.ZONE_Y1), (config.ZONE_X2, config.ZONE_Y1 + cl), zone_color, 5)

            cv2.putText(
                frame,
                zone_text,
                (config.ZONE_X1 + 10, config.ZONE_Y1 - 12),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                zone_color,
                2,
                cv2.LINE_AA
            )

        # ======================================
        # 5. Bottom Status Bar & Hotkeys
        # ======================================
        cv2.rectangle(frame, (0, h - 50), (w, h), (20, 20, 20), -1)
        cv2.line(frame, (0, h - 50), (w, h - 50), (60, 60, 60), 1)

        if unauthorized_detected:
            status_text = "STATUS : 🚨 UNAUTHORIZED ENTRY"
            status_color = (0, 0, 255)
        elif authorized_mode:
            status_text = "STATUS : 🛡️ AUTHORIZED ACCESS"
            status_color = (255, 200, 0)
        else:
            status_text = "STATUS : 🟢 SYSTEM MONITORING"
            status_color = (0, 255, 0)

        cv2.putText(
            frame,
            status_text,
            (20, h - 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.65,
            status_color,
            2,
            cv2.LINE_AA
        )

        hotkeys = "[Q] Quit  |  [S] Screenshot  |  [A] Toggle Auth Mode  |  [E] Toggle Email  |  [Z] Toggle Zone"
        cv2.putText(
            frame,
            hotkeys,
            (w - 680, h - 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.48,
            (180, 180, 180),
            1,
            cv2.LINE_AA
        )

        return frame
