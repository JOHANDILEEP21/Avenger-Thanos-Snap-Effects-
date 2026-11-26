import cv2
import mediapipe as mp
import numpy as np
import time

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

snap_triggered = False
vanish_progress = 0

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Flip for natural interaction
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Thumb tip (4), Middle finger tip (12)
            thumb = hand_landmarks.landmark[4]
            middle = hand_landmarks.landmark[12]

            h, w, _ = frame.shape
            thumb_pos = (int(thumb.x * w), int(thumb.y * h))
            middle_pos = (int(middle.x * w), int(middle.y * h))

            # Calculate distance between thumb and middle finger
            dist = np.linalg.norm(np.array(thumb_pos) - np.array(middle_pos))

            # If distance is small -> SNAP detected
            if dist < 40 and not snap_triggered:
                snap_triggered = True
                vanish_progress = 0
                print("✨ SNAP detected!")

    # Apply vanish effect if triggered
    if snap_triggered:
        vanish_progress += 5  # Speed of vanishing
        mask = np.zeros_like(frame, dtype=np.uint8)

        # Random noise fade effect
        noise = np.random.randint(0, 255, frame.shape, dtype=np.uint8)
        alpha = min(vanish_progress / 100, 1.0)
        frame = cv2.addWeighted(frame, 1 - alpha, noise, alpha, 0)

        if vanish_progress >= 100:
            snap_triggered = False  # Reset after vanish

    cv2.imshow("Thanos Snap Effect", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()
