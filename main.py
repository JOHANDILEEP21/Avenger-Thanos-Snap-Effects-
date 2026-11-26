import cv2
import mediapipe as mp
import numpy as np
import random
import time

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

# Step 1: Capture empty background for 5 seconds
print("📷 Please step out of the frame. Capturing background for 5 seconds...")
time.sleep(2)
bg_frames = []
start_time = time.time()

while time.time() - start_time < 5:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    bg_frames.append(frame)

background = np.median(bg_frames, axis=0).astype(np.uint8)  # static background
print("✅ Background captured! You can step in front of the camera now.")

# Variables
snap_triggered = False
particles = []
frame_count = 0
particle_size = 3
vanish_frames = 50

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    h, w, _ = frame.shape

    # Step 2: Detect snap gesture
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            thumb = hand_landmarks.landmark[4]
            middle = hand_landmarks.landmark[12]

            thumb_pos = (int(thumb.x * w), int(thumb.y * h))
            middle_pos = (int(middle.x * w), int(middle.y * h))

            dist = np.linalg.norm(np.array(thumb_pos) - np.array(middle_pos))

            if dist < 40 and not snap_triggered:
                snap_triggered = True
                frame_count = 0
                particles = []

                # Step 3: Convert the *person* area into particles
                diff = cv2.absdiff(frame, background)
                gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
                mask = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)[1]  # detect foreground

                # Split into particles where mask is person
                for y in range(0, h, particle_size):
                    for x in range(0, w, particle_size):
                        if mask[y:y+particle_size, x:x+particle_size].mean() > 50:
                            block = frame[y:y+particle_size, x:x+particle_size].copy()
                            particles.append({
                                "pos": np.array([x, y], dtype=float),
                                "vel": np.array([random.uniform(-2, 2), random.uniform(-5, -1)]),
                                "block": block
                            })

                print("✨ SNAP detected! Dusting away...")

    # Step 4: Apply dust effect
    if snap_triggered:
        dust_frame = background.copy()

        for p in particles:
            p["pos"] += p["vel"]
            p["vel"][1] += 0.2  # gravity effect

            x, y = int(p["pos"][0]), int(p["pos"][1])
            if 0 <= x < w - particle_size and 0 <= y < h - particle_size:
                dust_frame[y:y+particle_size, x:x+particle_size] = p["block"]

        frame = dust_frame
        frame_count += 1

        if frame_count > vanish_frames:
            snap_triggered = False  # reset after vanish

    cv2.imshow("Thanos Snap Dust Effect", frame)

    if cv2.waitKey(1) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
