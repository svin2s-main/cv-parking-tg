import cv2
import json
import numpy as np
import os

STREAM_URL = "http://192.168.1.100:8080/video"
JSON_PATH = "parking_spots.json"

parking_spots = {}
current_polygon = []


def draw_polygon(event, x, y, flags, param):
    global current_polygon, parking_spots

    if event == cv2.EVENT_LBUTTONDOWN:
        current_polygon.append([x, y])
        print(f"Point added: ({x}, {y})")

        if len(current_polygon) == 4:
            spot_name = input("Enter spot name (e.g., A1): ").strip()
            if spot_name:
                parking_spots[spot_name] = current_polygon.copy()
                print(f"Added spot '{spot_name}': {current_polygon}")
            current_polygon = []


print(f"Connecting to camera stream: {STREAM_URL}...")
cap = cv2.VideoCapture(STREAM_URL)

if not cap.isOpened():
    print("Error: Could not open IP camera stream! Check your IP address and network connection.")
    exit()

print("Connected! Press 'SPACE' to capture a frame for ROI selection.")
img = None

while True:
    ret, frame = cap.read()
    if not ret:
        print("Error: Failed to retrieve frame from stream.")
        break

    cv2.imshow("IP Camera Live - Press SPACE to capture", frame)
    key = cv2.waitKey(1) & 0xFF

    if key == ord(' '):
        img = frame.copy()
        break
    elif key == ord('q'):
        cap.release()
        cv2.destroyAllWindows()
        exit()

cap.release()
cv2.destroyAllWindows()

# Safe JSON loading
if os.path.exists(JSON_PATH) and os.path.getsize(JSON_PATH) > 0:
    try:
        with open(JSON_PATH, "r") as f:
            parking_spots = json.load(f)
    except json.JSONDecodeError:
        print(f"Warning: {JSON_PATH} is corrupted. Starting with an empty list.")
        parking_spots = {}

cv2.namedWindow("Polygon ROI Selector", cv2.WINDOW_NORMAL)
cv2.setMouseCallback("Polygon ROI Selector", draw_polygon)

print("\n--- ROI SELECTION MODE (4 POINTS) ---")
print("1. Left-click 4 times to set the corners of a parking spot.")
print("2. Enter the spot name in the console and press Enter.")
print("3. Press 'c' to cancel the current unfinished polygon.")
print("4. Press 's' to SAVE to JSON.")
print("5. Press 'q' to EXIT.\n")

while True:
    clone = img.copy()

    for spot_name, points in parking_spots.items():
        pts = np.array(points, np.int32).reshape((-1, 1, 2))
        cv2.polylines(clone, [pts], isClosed=True, color=(0, 255, 0), thickness=2)
        cv2.putText(clone, spot_name, tuple(points[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    if len(current_polygon) > 0:
        for pt in current_polygon:
            cv2.circle(clone, tuple(pt), 4, (0, 255, 255), -1)
        if len(current_polygon) > 1:
            pts = np.array(current_polygon, np.int32).reshape((-1, 1, 2))
            cv2.polylines(clone, [pts], isClosed=False, color=(0, 255, 255), thickness=1)

    cv2.imshow("Polygon ROI Selector", clone)
    key = cv2.waitKey(1) & 0xFF

    if key == ord('s'):
        with open(JSON_PATH, "w") as f:
            json.dump(parking_spots, f, indent=4)
        print(f"Successfully saved {len(parking_spots)} spots to {JSON_PATH}!")

    elif key == ord('c'):
        current_polygon = []
        print("Current unfinished polygon has been reset.")

    elif key == ord('q'):
        break

cv2.destroyAllWindows()