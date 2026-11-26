import cv2
import mediapipe as mp
import numpy as np
import random

# Mediapipe hand setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

snap_triggered = False
particles = []
frame_count = 0

# Parameters
particle_size = 4   # block size for dust
vanish_frames = 50  # duration of dust effect

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Thumb tip (4), Middle finger tip (12)
            h, w, _ = frame.shape
            thumb = hand_landmarks.landmark[4]
            middle = hand_landmarks.landmark[12]
            thumb_pos = (int(thumb.x * w), int(thumb.y * h))
            middle_pos = (int(middle.x * w), int(middle.y * h))

            dist = np.linalg.norm(np.array(thumb_pos) - np.array(middle_pos))

            # SNAP detected
            if dist < 40 and not snap_triggered:
                snap_triggered = True
                frame_count = 0
                particles = []

                # Break image into particles (blocks)
                for y in range(0, h, particle_size):
                    for x in range(0, w, particle_size):
                        block = frame[y:y+particle_size, x:x+particle_size].copy()
                        particles.append({
                            "pos": np.array([x, y], dtype=float),
                            "vel": np.array([random.uniform(-2, 2), random.uniform(-5, -1)]),
                            "block": block
                        })

                print("✨ SNAP detected! Dusting away...")

    # Apply dust effect
    if snap_triggered:
        dust_frame = np.zeros_like(frame)

        for p in particles:
            # Move particle
            p["pos"] += p["vel"]
            # Apply gravity
            p["vel"][1] += 0.2  

            x, y = int(p["pos"][0]), int(p["pos"][1])
            if 0 <= x < w - particle_size and 0 <= y < h - particle_size:
                dust_frame[y:y+particle_size, x:x+particle_size] = p["block"]

        frame = dust_frame
        frame_count += 1

        if frame_count > vanish_frames:
            snap_triggered = False  # Reset after full vanish

    cv2.imshow("Thanos Snap Dust Effect", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to quit
        break

cap.release()
cv2.destroyAllWindows()
