# 🛡️ VisionGuard AI — Intelligent Restricted Zone Monitoring System

VisionGuard AI is an AI-powered real-time computer vision security system built using **OpenCV** and **YOLOv8**. It monitors defined restricted zones, detects unauthorized human intrusions, records evidence, logs incidents to CSV, dispatches email alerts to security personnel, and features a professional real-time dashboard UI.

---

## ✨ Features

- 📹 **Live Webcam Surveillance**: Real-time video processing powered by OpenCV.
- 🎯 **YOLOv8 Object Detection**: High-accuracy detection of people and objects.
- 🚨 **Restricted Zone Intrusion Alert**: Dynamic visual polygon box detecting zone entry.
- 📸 **Automatic Screenshot Capture**: Timestamped evidence captured during intrusion.
- 🎥 **Auto Video Recording**: Automatic video clip recording stored when an intrusion occurs.
- 📝 **CSV Incident Logging**: Detailed records saved to `logs/incident_log.csv`.
- 📧 **Async Email Alerts**: Non-blocking SMTP email notification with attached screenshot.
- 🛡️ **Authorized Person Mode**: Quick hotkey override to bypass false alarms for verified personnel.
- 💻 **Professional HUD Dashboard**: Real-time FPS, live time, alert stats, object breakdown, and status bar.

---

## 📁 Project Architecture

```text
VisionGuard_AI/
 ├── config.py         # Central settings (Zone coordinates, SMTP email, thresholds)
 ├── logger.py         # CSV incident log recorder
 ├── mailer.py         # Asynchronous background email alert dispatcher
 ├── recorder.py       # Evidence manager (Auto screenshots & video recording)
 ├── dashboard.py      # OpenCV UI HUD overlay renderer
 └── vision_guard.py   # Main application entry point & YOLO execution loop
```

---

## 🚀 Setup & Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/VisionGuard_AI.git
   cd VisionGuard_AI
   ```

2. **Install Dependencies**:
   ```bash
   pip install opencv-python ultralytics
   ```

3. **Run the Application**:
   ```bash
   python vision_guard.py
   ```

---

## ⌨️ Hotkey Controls

| Hotkey | Action |
| :--- | :--- |
| **`[Q]`** or **`[ESC]`** | Exit application safely |
| **`[S]`** | Save manual evidence screenshot |
| **`[A]`** | Toggle Authorized Person Override Mode |
| **`[E]`** | Toggle Email Alerts ON/OFF |
| **`[Z]`** | Toggle Restricted Zone Monitoring ON/OFF |
| **`[R]`** | Reset Alert Counter to 0 |
