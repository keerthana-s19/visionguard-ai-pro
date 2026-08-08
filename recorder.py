import cv2
import os
import time
from datetime import datetime
import config

class EvidenceManager:
    def __init__(self):
        self.last_screenshot_time = 0
        self.is_recording = False
        self.video_writer = None
        self.current_video_path = ""
        self.last_intrusion_time = 0

    def capture_screenshot(self, frame, is_manual=False):
        """Saves a timestamped screenshot image."""
        now = datetime.now()
        timestamp = now.strftime("%Y%m%d_%H%M%S")
        prefix = "manual" if is_manual else "alert"
        filename = f"{prefix}_{timestamp}.jpg"
        filepath = os.path.join(config.SCREENSHOT_DIR, filename)
        
        cv2.imwrite(filepath, frame)
        print(f"[EVIDENCE] Screenshot saved to: {filepath}")
        return filepath

    def should_trigger_cooldown(self, cooldown_seconds=config.ALERT_COOLDOWN_SECONDS):
        """Checks if cooldown period has elapsed since last automatic trigger."""
        current_time = time.time()
        if current_time - self.last_screenshot_time >= cooldown_seconds:
            self.last_screenshot_time = current_time
            return True
        return False

    def update_recording(self, frame, is_unauthorized):
        """Manages automatic video recording during unauthorized intrusions."""
        current_time = time.time()

        if is_unauthorized:
            self.last_intrusion_time = current_time
            if not self.is_recording:
                # Start new recording
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"intrusion_{timestamp}.avi"
                self.current_video_path = os.path.join(config.RECORDING_DIR, filename)
                
                height, width = frame.shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*'XVID')
                self.video_writer = cv2.VideoWriter(
                    self.current_video_path,
                    fourcc,
                    20.0,
                    (width, height)
                )
                self.is_recording = True
                print(f"[RECORDING STARTED] {self.current_video_path}")

        # Continue writing frame if recording
        if self.is_recording and self.video_writer is not None:
            self.video_writer.write(frame)

            # Check if post-record buffer time has passed without intrusion
            if not is_unauthorized and (current_time - self.last_intrusion_time > config.VIDEO_POST_RECORD_TIME):
                self.stop_recording()

    def stop_recording(self):
        """Finalizes and closes active video recording."""
        if self.is_recording and self.video_writer is not None:
            self.video_writer.release()
            self.video_writer = None
            self.is_recording = False
            print(f"[RECORDING STOPPED] Saved to {self.current_video_path}")
            saved_path = self.current_video_path
            self.current_video_path = ""
            return saved_path
        return ""
