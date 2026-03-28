from ultralytics import YOLO
import cv2

# Load YOLOv8 model (pretrained)
model = YOLO("yolov8n.pt")  # small model, fast

# Open video
cap = cv2.VideoCapture("traffic.mp4")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame)  # detect objects

    # Draw results on frame
    annotated_frame = results[0].plot()

    cv2.imshow("YOLO Detection", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()