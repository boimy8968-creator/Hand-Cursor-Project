import cv2
import mediapipe as mp
from pathlib import Path
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import socket
MODEL_PATH = Path(__file__).with_name("hand_landmarker.task")

base_options = python.BaseOptions(model_asset_path = str(MODEL_PATH))
options = vision.HandLandmarkerOptions(
    base_options = base_options,
    num_hands = 2,
    min_hand_detection_confidence = 0.7,
    min_hand_presence_confidence = 0.7,
    min_tracking_confidence = 0.7
)

landmarker = vision.HandLandmarker.create_from_options(options)

def count_fingers(landmarks):
    fingers = []
    fingers.append(landmarks[4].x < landmarks[3].x)
    for tip in [8, 12, 16, 20]:
        fingers.append(landmarks[tip].y < landmarks[tip - 2].y)
    return fingers.count(True)

cap = cv2.VideoCapture(0)
threshold = 100
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
is_pinched = False
curr_x = 0
curr_y = 0
while True:
    success, img = cap.read()
    if not success:
        break
    frame = cv2.flip(img, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_image = mp.Image(image_format = mp.ImageFormat.SRGB, data = rgb)
    result = landmarker.detect(mp_image)
    point_list = []
    if result.hand_landmarks:
        for hand_landmarks in result.hand_landmarks:
            finger_count = count_fingers(hand_landmarks)

            h,w,c = frame.shape
            for lm in hand_landmarks:
                cx, cy = int(lm.x * w), int(lm.y * h)
                point_list.append((cx, cy))
                cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)
            middle = point_list[4]
            index = point_list[8]
            distance = math.dist(middle, index)
            index_en_x = int((index[0]/640)*1920)
            index_en_y = int((index[1]/480)*1080)
            alpha = 0.2
            curr_x = curr_x + alpha * (index_en_x - curr_x)
            curr_y = curr_y + alpha * (index_en_y - curr_y)
            sock.sendto(f"MOVE:{int(curr_x)}:{int(curr_y)}".encode(), ("127.0.0.1", 5005))
            if distance < 25 and is_pinched == False:
                sock.sendto("GRAB".encode(), ("127.0.0.1", 5005))
                is_pinched = True
                print("success")
            elif distance > 30 and is_pinched == True:
                sock.sendto("DROP".encode(), ("127.0.0.1", 5005))
                is_pinched = False
    cv2.imshow("Image", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break