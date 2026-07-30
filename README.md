<p align="right">
  <a href="./README.ru.md">🇷🇺 Русский</a>
</p>

# 🅿️ Smart Parking System (YOLOv8 + OpenCV + Telegram Bot)

An intelligent real-time parking monitoring system powered by Computer Vision, YOLOv8 object detection, and an asynchronous Telegram bot for instant notifications.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![YOLOv8](https://img.shields.io/badge/Ultralytics-YOLOv8-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-red.svg)
![aiogram](https://img.shields.io/badge/aiogram-3.x-blue.svg)

---

## 🌟 Features

- **Real-time Vehicle Detection** — detects cars, motorcycles, trucks, and buses using **YOLOv8**.
- **Interactive Parking Spot Editor** — easily define polygonal parking spaces directly on a live video stream.
- **Accurate IoU Calculation** — uses the `Shapely` library to calculate the exact overlap between a detected vehicle and a parking spot, eliminating false positives from passing traffic.
- **Modern HUD Overlay** — transparent parking zone visualization (Green = Free, Red = Occupied) with a live statistics dashboard.
- **Asynchronous Telegram Bot (aiogram 3)**:
  - `/status` — receive the current parking status along with the latest camera snapshot.
  - Instant notifications whenever a parking spot becomes occupied or available.

---

## 🛠 Tech Stack

- **Language:** Python 3.10+
- **Computer Vision:** OpenCV, Ultralytics YOLOv8
- **Geometry:** Shapely
- **Telegram API:** aiogram 3.x
- **Async:** asyncio

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/svin2s-main/cv-parking-tg.git
cd cv-parking-tg
```

### 2. Install Dependencies

```bash
pip install opencv-python ultralytics shapely aiogram
```

### 3. Configure Parking Spots

Launch the interactive ROI selection tool:

```bash
python select_roi.py
```

Then:

1. Left-click four times to define the corners of a parking spot.
2. Enter the spot name (for example, `A1`).
3. Press **S** to save the coordinates into `parking_spots.json`.

### 4. Configure the Telegram Bot

Open `parking_system.py` and provide your credentials:

```python
BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"
STREAM_URL = "http://192.168.1.100:8080/video"
```

### 5. Run the System

```bash
python parking_system.py
```

---

## 📸 Screenshots

- Live monitoring dashboard
- `/status` response with an annotated camera frame

<p align="center">
  <img src="./assets/1.jpg" width="400">
  <img src="./assets/2.png" width="400">
</p>

---
## 🎥 Demo

Watch the system in action:

▶️ https://youtu.be/qx8nZ7Aw8h8

---
## 📄 License

MIT
