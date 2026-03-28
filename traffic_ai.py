import cv2
import numpy as np
from ultralytics import YOLO
import matplotlib.pyplot as plt
from tkinter import Tk, Button, Label, filedialog, Toplevel
import threading
import time
import csv
from datetime import datetime
import pandas as pd

# ------------------------------
# AUTHENTICATION MODULE
# ------------------------------
def login():
    username = input("Enter username: ")
    password = input("Enter password: ")

    if username == "sandaru" and password == "1234":
        print("Login successful ✅")
        return True
    else:
        print("Login failed ❌")
        return False

if not login():
    exit()

# ------------------------------
# GLOBAL VARIABLES
# ------------------------------
caps = []
video_paths = []
running = False
frame_width = 480
frame_height = 360

green_idx = 0
min_green_time = 5
green_start_time = time.time()
traffic_light = ["GREEN", "RED", "RED", "RED"]

csv_file = "traffic_report.csv"

# Initialize CSV
with open(csv_file, mode='w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(["Timestamp", "Lane1", "Lane2", "Lane3", "Lane4", "GreenLane", "AmbulanceLane"])

# ------------------------------
# LOAD MODEL
# ------------------------------
model = YOLO("yolov8n.pt")

# ------------------------------
# OBJECT DETECTION MODULE
# ------------------------------
def detect_vehicles_ambulance(frame):
    vehicles = 0
    ambulance_present = False

    results = model(frame)

    for obj in results[0].boxes:
        cls = int(obj.cls)

        if cls in [2,3,5,7]:
            x1, y1, x2, y2 = map(int, obj.xyxy[0])
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0,255,0), 2)

            # Top 30% check (fix false positives)
            height = y2 - y1
            top_crop = frame[y1:y1 + int(0.3*height), x1:x2]

            if top_crop.shape[0] > 0 and top_crop.shape[1] > 0:
                hsv = cv2.cvtColor(top_crop, cv2.COLOR_BGR2HSV)

                lower_red1 = np.array([0,100,100])
                upper_red1 = np.array([10,255,255])
                lower_red2 = np.array([160,100,100])
                upper_red2 = np.array([179,255,255])

                mask = cv2.inRange(hsv, lower_red1, upper_red1) + \
                       cv2.inRange(hsv, lower_red2, upper_red2)

                contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                for cnt in contours:
                    x, y, w, h = cv2.boundingRect(cnt)
                    if w > 0.4*top_crop.shape[1] and h < 0.5*top_crop.shape[0]:
                        ambulance_present = True
                        cv2.putText(frame, "AMBULANCE", (x1, y2+15),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)
                        break

            vehicles += 1

    return vehicles, ambulance_present, frame

# ------------------------------
# TRAFFIC LOGIC MODULE
# ------------------------------
def update_traffic(counts, ambulance_flags, green_idx, green_start_time):
    current_time = time.time()

    # Ambulance override
    for i, flag in enumerate(ambulance_flags):
        if flag:
            return i, current_time

    # Normal logic with delay
    if current_time - green_start_time >= min_green_time:
        max_idx = counts.index(max(counts))
        if max_idx != green_idx:
            return max_idx, current_time

    return green_idx, green_start_time

# ------------------------------
# GUI FUNCTIONS
# ------------------------------
def select_videos():
    global video_paths
    video_paths = []
    for i in range(4):
        path = filedialog.askopenfilename(title=f"Select video {i+1}")
        if not path:
            return
        video_paths.append(path)

def start_simulation():
    global caps, running

    caps = [cv2.VideoCapture(p) for p in video_paths]

    running = True
    threading.Thread(target=process_frames).start()

def stop_simulation():
    global running
    running = False
    time.sleep(1)
    show_summary()

# ------------------------------
# MAIN PROCESS
# ------------------------------
def process_frames():
    global green_idx, green_start_time, running

    plt.ion()
    fig, ax = plt.subplots()
    bar = ax.bar(["L1","L2","L3","L4"], [0,0,0,0])

    while running:
        frames, counts, ambulance_flags = [], [], []

        for cap in caps:
            ret, frame = cap.read()
            if not ret:
                running = False
                break

            frame = cv2.resize(frame, (frame_width, frame_height))
            vehicles, ambulance, frame = detect_vehicles_ambulance(frame)

            frames.append(frame)
            counts.append(vehicles)
            ambulance_flags.append(ambulance)

        if len(frames) < 4:
            break

        # Traffic logic
        green_idx, green_start_time = update_traffic(
            counts, ambulance_flags, green_idx, green_start_time
        )

        # Draw lights
        for i, frame in enumerate(frames):
            cv2.rectangle(frame, (10,10), (60,110), (0,0,0), -1)
            color = (0,255,0) if i==green_idx else (0,0,255)
            cv2.circle(frame, (35,75), 15, color, -1)

        # Combine grid
        grid = np.vstack((
            np.hstack((frames[0], frames[1])),
            np.hstack((frames[2], frames[3]))
        ))

        cv2.imshow("Traffic AI", grid)

        # Save CSV
        timestamp = datetime.now().strftime("%H:%M:%S")
        with open(csv_file, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, *counts, green_idx+1,
                             next((i+1 for i,v in enumerate(ambulance_flags) if v), "None")])

        # Update graph
        for i, v in enumerate(counts):
            bar[i].set_height(v)
        fig.canvas.draw()
        fig.canvas.flush_events()

        if cv2.waitKey(1) == ord('q'):
            break

    for cap in caps:
        cap.release()
    cv2.destroyAllWindows()

# ------------------------------
# SUMMARY
# ------------------------------
def show_summary():
    df = pd.read_csv(csv_file)
    total = df[["Lane1","Lane2","Lane3","Lane4"]].sum()

    win = Toplevel(root)
    Label(win, text=f"Total Vehicles:\n{total}").pack()

    plt.figure()
    total.plot(kind='bar')
    plt.title("Traffic Summary")
    plt.show()

# ------------------------------
# GUI
# ------------------------------
root = Tk()
root.title("Traffic AI System")

Button(root, text="Select Videos", command=select_videos).pack(pady=10)
Button(root, text="Start", command=start_simulation).pack(pady=10)
Button(root, text="Stop", command=stop_simulation).pack(pady=10)

root.mainloop()