import smtplib
import threading
import os
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
import config

class EmailAlertManager:
    def __init__(self):
        self.enabled = config.EMAIL_ALERTS_ENABLED

    def toggle_email(self):
        self.enabled = not self.enabled
        return self.enabled

    def send_alert(self, screenshot_path, intruder_count, objects_summary):
        """Dispatches an email alert in a background thread to prevent UI freezing."""
        if not self.enabled:
            return

        thread = threading.Thread(
            target=self._send_email_thread,
            args=(screenshot_path, intruder_count, objects_summary),
            daemon=True
        )
        thread.start()

    def _send_email_thread(self, screenshot_path, intruder_count, objects_summary):
        try:
            now_str = datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
            
            msg = MIMEMultipart()
            msg['Subject'] = f"🚨 SECURITY ALERT: Unauthorized Intrusion Detected ({now_str})"
            msg['From'] = config.SENDER_EMAIL
            msg['To'] = config.RECIPIENT_EMAIL

            body = f"""
            <h2>🚨 VisionGuard AI Security Alert</h2>
            <p>An unauthorized entry was detected in the <b>Restricted Zone</b>.</p>
            <ul>
                <li><b>Timestamp:</b> {now_str}</li>
                <li><b>Intruders Detected:</b> {intruder_count}</li>
                <li><b>Total Objects in Frame:</b> {objects_summary}</li>
            </ul>
            <p>Please review the attached evidence screenshot immediately.</p>
            <hr>
            <p><i>Automated dispatch from VisionGuard AI System</i></p>
            """
            msg.attach(MIMEText(body, 'html'))

            if screenshot_path and os.path.exists(screenshot_path):
                with open(screenshot_path, 'rb') as f:
                    img_data = f.read()
                    image = MIMEImage(img_data, name=os.path.basename(screenshot_path))
                    msg.attach(image)

            server = smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT)
            server.starttls()
            server.login(config.SENDER_EMAIL, config.SENDER_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"[MAIL SUCCESS] Security alert email sent to {config.RECIPIENT_EMAIL}")

        except Exception as e:
            print(f"[MAIL NOTICE] Email alert not sent (Check config/credentials): {e}")
