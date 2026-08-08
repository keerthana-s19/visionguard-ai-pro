import csv
import os
from datetime import datetime
from config import LOG_FILE_PATH

class IncidentLogger:
    def __init__(self, log_path=LOG_FILE_PATH):
        self.log_path = log_path
        self._init_csv()

    def _init_csv(self):
        """Creates CSV header if the log file doesn't exist."""
        if not os.path.exists(self.log_path):
            with open(self.log_path, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    "Timestamp",
                    "Event Type",
                    "Status",
                    "Intruders Count",
                    "Objects Detected",
                    "Screenshot Path",
                    "Video Path",
                    "Email Sent"
                ])

    def log_incident(self, event_type, status, intruder_count, objects_detected, screenshot_path="", video_path="", email_sent=False):
        """Appends an incident record to the CSV file."""
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        objects_str = ", ".join([f"{k}:{v}" for k, v in objects_detected.items()]) if objects_detected else "None"
        
        try:
            with open(self.log_path, mode="a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow([
                    now_str,
                    event_type,
                    status,
                    intruder_count,
                    objects_str,
                    screenshot_path,
                    video_path,
                    "YES" if email_sent else "NO"
                ])
            print(f"[LOG] Incident logged: {event_type} at {now_str}")
        except Exception as e:
            print(f"[LOG ERROR] Failed to write incident log: {e}")
