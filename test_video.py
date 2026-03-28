import cv2

# Open video
cap = cv2.VideoCapture("traffic.mp4")

if not cap.isOpened():
    print("Error: Could not open video")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        break
    cv2.imshow("Video", frame)

    # Press Q to quit
    if cv2.waitKey(30) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()