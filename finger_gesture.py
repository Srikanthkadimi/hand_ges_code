# AUTHOR :- SRIKANTH KADIMI
# PROJECT :- FINGER_GESTURE
import cv2
import mediapipe as mp
import serial
import time

arduino = serial.Serial('COM3', 9600) # depends on 'COM port' cable
time.sleep(2)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

previous_data = ""

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    finger_status = [0,0,0,0,0]  # Thumb, Index, Middle, Ring, Little

    if result.multi_hand_landmarks and result.multi_handedness:
        for hand_landmarks, handedness in zip(result.multi_hand_landmarks, result.multi_handedness):

            if handedness.classification[0].label == "Right":

                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                lm = hand_landmarks.landmark

                # Thumb
                if lm[4].x < lm[3].x:
                    finger_status[0] = 1

                # Other fingers
                tips = [8,12,16,20]
                pips = [6,10,14,18]

                for i in range(4):
                    if lm[tips[i]].y < lm[pips[i]].y:
                        finger_status[i+1] = 1

    data = ''.join(map(str, finger_status))

    if data != previous_data:
        arduino.write(data.encode())
        previous_data = data

    cv2.putText(frame, f'Status: {data}',
                (20,50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1, (0,255,0), 2)

    cv2.imshow("Finger LED Control", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()


