import asyncio
import cv2
import json
import numpy as np
import os
import time
from ultralytics import YOLO
from shapely.geometry import Polygon

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import BufferedInputFile

# ==================== CONFIGURATION ====================
STREAM_URL = "http://192.168.1.100:8080/video"
JSON_PATH = "parking_spots.json"
CHECK_INTERVAL_SECONDS = 30
OCCUPANCY_THRESHOLD = 0.15

BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
CHAT_ID = "YOUR_CHAT_ID_HERE"

model = YOLO("yolov8n.pt")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

global_frame = None
global_occupancy = {}
last_occupancy_state = {}

if not os.path.exists(JSON_PATH):
    print(f"Error: {JSON_PATH} not found. Please run select_roi.py first!")
    exit()

with open(JSON_PATH, "r") as f:
    parking_spots = json.load(f)


# ==================== UI DRAWING ====================
def draw_ui_dashboard(img, free_count, occupied_count, total_spots, next_check_in):
    overlay = img.copy()
    h, w, _ = img.shape
    cv2.rectangle(overlay, (0, 0), (w, 70), (20, 20, 20), -1)
    cv2.addWeighted(overlay, 0.75, img, 0.25, 0, img)

    cv2.putText(img, "PARKING MONITOR", (20, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)

    stat_x = 320
    cv2.rectangle(img, (stat_x, 15), (stat_x + 150, 50), (40, 160, 40), -1)
    cv2.putText(img, f"FREE: {free_count}/{total_spots}", (stat_x + 10, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

    cv2.rectangle(img, (stat_x + 165, 15), (stat_x + 315, 50), (40, 40, 200), -1)
    cv2.putText(img, f"BUSY: {occupied_count}/{total_spots}", (stat_x + 175, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

    timer_text = f"Next check: {max(0, int(next_check_in))}s"
    cv2.putText(img, timer_text, (w - 220, 42), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1, cv2.LINE_AA)
    cv2.line(img, (0, 70), (w, 70), (0, 255, 200), 2)


def draw_parking_spots(img, occupancy_status):
    overlay = img.copy()
    for spot_name, points in parking_spots.items():
        pts = np.array(points, np.int32).reshape((-1, 1, 2))
        is_occupied = occupancy_status.get(spot_name, False)

        fill_color = (40, 40, 220) if is_occupied else (40, 200, 40)
        border_color = (0, 0, 255) if is_occupied else (0, 255, 0)

        cv2.fillPoly(overlay, [pts], fill_color)
        cv2.polylines(img, [pts], isClosed=True, color=border_color, thickness=2, lineType=cv2.LINE_AA)

        x, y = points[0]
        label = f"{spot_name}"
        (w_txt, h_txt), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
        cv2.rectangle(img, (x, y - h_txt - 10), (x + w_txt + 10, y + 4), border_color, -1)
        cv2.putText(img, label, (x + 5, y - 3), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2, cv2.LINE_AA)

    cv2.addWeighted(overlay, 0.35, img, 0.65, 0, img)


# ==================== TELEGRAM HANDLERS ====================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Hello! I am the Smart Parking Monitoring Bot.\n\n"
        "Available commands:\n"
        "/status — Get real-time parking status and camera snapshot."
    )


@dp.message(Command("status"))
async def cmd_status(message: types.Message):
    global global_frame, global_occupancy

    if global_frame is None or not global_occupancy:
        await message.answer("⏳ System is initializing or camera stream is unavailable...")
        return

    total_spots = len(parking_spots)
    free_spots = [spot for spot, is_busy in global_occupancy.items() if not is_busy]
    free_count = len(free_spots)

    free_list_str = ", ".join(free_spots) if free_spots else "No free spots available"
    caption = (
        f"📊 **Parking Status:**\n"
        f"🟢 Available: **{free_count}/{total_spots}**\n"
        f"🅿️ Free spots: **{free_list_str}**"
    )

    _, encoded_img = cv2.imencode(".jpg", global_frame)
    photo_bytes = encoded_img.tobytes()
    photo_file = BufferedInputFile(photo_bytes, filename="parking_status.jpg")

    await message.answer_photo(photo=photo_file, caption=caption, parse_mode="Markdown")


# ==================== NOTIFICATIONS ====================
async def check_and_notify_changes(current_occupancy):
    global last_occupancy_state

    if not last_occupancy_state:
        last_occupancy_state = current_occupancy.copy()
        return

    for spot_name, is_busy in current_occupancy.items():
        was_busy = last_occupancy_state.get(spot_name, False)

        if was_busy and not is_busy:
            msg = f"🎉 **Spot {spot_name} is now AVAILABLE!**"
            print(f"[TG Notify] {msg}")
            try:
                await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
            except Exception as e:
                print(f"Error sending Telegram notification: {e}")

        elif not was_busy and is_busy:
            msg = f"🚗 **Spot {spot_name} is now OCCUPIED.**"
            print(f"[TG Notify] {msg}")
            try:
                await bot.send_message(chat_id=CHAT_ID, text=msg, parse_mode="Markdown")
            except Exception as e:
                print(f"Error sending Telegram notification: {e}")

    last_occupancy_state = current_occupancy.copy()


# ==================== MAIN LOOP ====================
async def video_processing_loop():
    global global_frame, global_occupancy

    print(f"Connecting to stream: {STREAM_URL}...")
    cap = cv2.VideoCapture(STREAM_URL)

    if not cap.isOpened():
        print("Error: Could not open IP camera stream!")
        return

    cv2.namedWindow("Parking Management System", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Parking Management System", 1280, 720)

    last_check_time = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Frame read error. Reconnecting...")
            cap.open(STREAM_URL)
            await asyncio.sleep(1)
            continue

        current_time = time.time()
        time_since_check = current_time - last_check_time

        if time_since_check >= CHECK_INTERVAL_SECONDS or last_check_time == 0:
            last_check_time = current_time

            for _ in range(5):
                cap.grab()
            _, fresh_frame = cap.retrieve()
            if fresh_frame is not None:
                frame = fresh_frame

            results = model(frame, classes=[2, 3, 5, 7], conf=0.4, verbose=False)
            car_boxes = results[0].boxes.xyxy.cpu().numpy() if len(results[0].boxes) > 0 else []

            current_occupancy = {}
            for spot_name, points in parking_spots.items():
                spot_poly = Polygon(points)
                spot_area = spot_poly.area
                is_occupied = False

                if spot_area > 0:
                    for box in car_boxes:
                        bx1, by1, bx2, by2 = box
                        car_poly = Polygon([(bx1, by1), (bx2, by1), (bx2, by2), (bx1, by2)])
                        intersection_area = spot_poly.intersection(car_poly).area
                        overlap_ratio = intersection_area / spot_area

                        if overlap_ratio >= OCCUPANCY_THRESHOLD:
                            is_occupied = True
                            break

                current_occupancy[spot_name] = is_occupied

            global_occupancy = current_occupancy
            await check_and_notify_changes(current_occupancy)

        display_frame = frame.copy()
        draw_parking_spots(display_frame, global_occupancy)

        occupied_count = sum(1 for status in global_occupancy.values() if status)
        total_spots = len(parking_spots)
        free_count = total_spots - occupied_count
        next_check_in = CHECK_INTERVAL_SECONDS - (current_time - last_check_time)

        draw_ui_dashboard(display_frame, free_count, occupied_count, total_spots, next_check_in)

        global_frame = display_frame.copy()

        cv2.imshow("Parking Management System", display_frame)

        if cv2.waitKey(30) & 0xFF == ord('q'):
            break

        await asyncio.sleep(0.01)

    cap.release()
    cv2.destroyAllWindows()


async def main():
    await asyncio.gather(
        dp.start_polling(bot),
        video_processing_loop()
    )

if __name__ == "__main__":
    asyncio.run(main())