import cv2
import time
import mediapipe as mp
import pyautogui
import math
import wmi  # for brightness

# Initialize webcam
cap = cv2.VideoCapture(0)
prev_time = 0
screen_w, screen_h = pyautogui.size()
brightness = 50  # Starting brightness level
c = wmi.WMI(namespace='wmi')
methods = c.WmiMonitorBrightnessMethods()[0]

# Initialize MediaPipe
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

# Finger tip IDs
tip_ids = [4, 8, 12, 16, 20]

# windows management instrumentation
def set_brightness(level):
    global methods
    methods.WmiSetBrightness(level, 0)

def count_fingers(hand_landmarks): # finger count function
    fingers = []

    # Thumb it check the horizontal position
    if hand_landmarks.landmark[tip_ids[0]].x < hand_landmarks.landmark[tip_ids[0] - 1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other 4 fingers
    for id in range(1, 5):
        if hand_landmarks.landmark[tip_ids[id]].y < hand_landmarks.landmark[tip_ids[id] - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers
# main loop
while True:
    # read and process fram
    success, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    # hand landmark detection at least of one hand .
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # index finger and thumb  Coordinates
            x1 = int(hand_landmarks.landmark[8].x * w)  # Index
            y1 = int(hand_landmarks.landmark[8].y * h)
            x2 = int(hand_landmarks.landmark[4].x * w)  # Thumb
            y2 = int(hand_landmarks.landmark[4].y * h)

            # count the fingers
            fingers = count_fingers(hand_landmarks)
            total_fingers = fingers.count(1)

            # Mouse Move
            if fingers == [0, 1, 0, 0, 0]:
                screen_x = int(hand_landmarks.landmark[8].x * screen_w)
                screen_y = int(hand_landmarks.landmark[8].y * screen_h)
                pyautogui.moveTo(screen_x, screen_y)
                cv2.putText(frame, "Mouse Move", (10, 430), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

            # Mouse Click
            distance = math.hypot(x2 - x1, y2 - y1)
            if fingers[0] == 1 and fingers[1] == 1 and distance < 40:
                pyautogui.click()
                cv2.putText(frame, "Click", (10, 460), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

            # Media Player
            if total_fingers == 5:
                pyautogui.press('playpause')
                cv2.putText(frame, "Play/Pause", (10, 420), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 200), 2)
                time.sleep(1)
            elif total_fingers == 2:
                pyautogui.press('nexttrack')
                cv2.putText(frame, "Next Track", (10, 420), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                time.sleep(1)
            elif total_fingers == 3:
                pyautogui.press('prevtrack')
                cv2.putText(frame, "Previous Track", (10, 420), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)
                time.sleep(1)

            # Scroll
            if total_fingers == 1 and fingers[0] == 1:
                pyautogui.scroll(100)
                cv2.putText(frame, "Scroll Up", (10, 390), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            elif total_fingers == 0:
                pyautogui.scroll(-100)
                cv2.putText(frame, "Scroll Down", (10, 390), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 100, 100), 2)

            # Volume Up: Index + Middle + Ring
            if fingers == [0, 1, 1, 1, 0]:
                pyautogui.press('volumeup')
                cv2.putText(frame, "Volume Up", (10, 330), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                time.sleep(1)

            # Volume Down: Index + Middle
            elif fingers == [0, 1, 1, 0, 0]:
                pyautogui.press('volumedown')
                cv2.putText(frame, "Volume Down", (10, 330), cv2.FONT_HERSHEY_SIMPLEX, 1, (150, 0, 255), 2)
                time.sleep(1)

            # Brightness Up: Index + Pinky
            elif fingers == [0, 1, 0, 0, 1]:
                brightness = min(100, brightness + 10)
                set_brightness(brightness)
                cv2.putText(frame, f"Brightness Up: {brightness}", (10, 270), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
                time.sleep(1)

            # Brightness Down: Middle + Ring
            elif fingers == [0, 0, 1, 1, 0]:
                brightness = max(10, brightness - 10)q
                set_brightness(brightness)
                cv2.putText(frame, f"Brightness Down: {brightness}", (10, 270), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 150), 2)
                time.sleep(1)

    # FPS
    curr_time = time.time()
    fps = 1 / (curr_time - prev_time)
    prev_time = curr_time
    cv2.putText(frame, f'FPS: {int(fps)}', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 0), 2)

    cv2.imshow("Gesture-Controlled Assistant", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
