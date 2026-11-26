import cv2
import mediapipe as mp
import numpy as np
import random
import time
import pygame

# Init sound system
pygame.mixer.init()
# snap_sound = pygame.mixer.Sound(r"C:\Users\johan\OneDrive\Desktop\DS Python\Deep learning\Thanos_snapping\Sounds\iron_man_snap.mp3")
dust_sound = pygame.mixer.Sound(r"C:\Users\johan\OneDrive\Desktop\DS Python\Deep learning\Avengers_snapping\Sounds\avengers_dust_sound.mp3")

snap_sound = pygame.mixer.Sound(r"C:\Users\johan\OneDrive\Desktop\DS Python\Deep learning\Avengers_snapping\Sounds\avengers_dust_sound.mp3")

# Mediapipe setup
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.7)

cap = cv2.VideoCapture(0)

# Load Infinity Stones overlay (PNG with transparent background)
stones = cv2.imread(r"C:\Users\johan\OneDrive\Desktop\DS Python\Deep learning\Thanos_snapping\Stones.jpg", cv2.IMREAD_UNCHANGED)

# Step 1: Capture background for 5 seconds
print("📷 Please step out of frame. Capturing background...")
time.sleep(2)
bg_frames = []
start_time = time.time()

while time.time() - start_time < 5:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    bg_frames.append(frame)

background = np.median(bg_frames, axis=0).astype(np.uint8)
print("✅ Background captured!")

# Variables
snap_triggered = False
particles = []
frame_count = 0
particle_size = 3
vanish_frames = 50

def overlay_image(bg, fg, pos):
    """Overlay RGBA fg image onto bg at position (x,y)."""
    x, y = pos
    h, w = fg.shape[:2]
    if y+h > bg.shape[0] or x+w > bg.shape[1]:
        return bg
    alpha_fg = fg[:, :, 3] / 255.0
    alpha_bg = 1.0 - alpha_fg
    for c in range(0, 3):
        bg[y:y+h, x:x+w, c] = (alpha_fg * fg[:, :, c] +
                               alpha_bg * bg[y:y+h, x:x+w, c])
    return bg

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb_frame)

    h, w, _ = frame.shape

    # Detect snap gesture + draw gauntlet stones
    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Thumb tip (4), Middle finger tip (12), Wrist (0)
            thumb = hand_landmarks.landmark[4]
            middle = hand_landmarks.landmark[12]
            wrist = hand_landmarks.landmark[0]

            thumb_pos = (int(thumb.x * w), int(thumb.y * h))
            middle_pos = (int(middle.x * w), int(middle.y * h))
            wrist_pos = (int(wrist.x * w), int(wrist.y * h))

            dist = np.linalg.norm(np.array(thumb_pos) - np.array(middle_pos))

            # Overlay infinity stones near wrist
            if stones is not None:
                s_h, s_w = stones.shape[:2]
                pos = (wrist_pos[0] - s_w//4, wrist_pos[1] - s_h//4)
                frame = overlay_image(frame, stones, pos)

            # SNAP detected
            if dist < 40 and not snap_triggered:
                snap_triggered = True
                frame_count = 0
                particles = []

                # Play snap sound
                snap_sound.play()

                # Detect foreground (person)
                diff = cv2.absdiff(frame, background)
                gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
                mask = cv2.threshold(gray, 40, 255, cv2.THRESH_BINARY)[1]

                for y in range(0, h, particle_size):
                    for x in range(0, w, particle_size):
                        if mask[y:y+particle_size, x:x+particle_size].mean() > 50:
                            block = frame[y:y+particle_size, x:x+particle_size].copy()
                            particles.append({
                                "pos": np.array([x, y], dtype=float),
                                "vel": np.array([random.uniform(-2, 2), random.uniform(-5, -1)]),
                                "block": block
                            })

                # Play dusting sound
                dust_sound.play()
                print("✨ SNAP detected! Dusting away...")

    # Apply dust effect
    if snap_triggered:
        dust_frame = background.copy()

        for p in particles:
            p["pos"] += p["vel"]
            p["vel"][1] += 0.2  # gravity

            x, y = int(p["pos"][0]), int(p["pos"][1])
            if 0 <= x < w - particle_size and 0 <= y < h - particle_size:
                dust_frame[y:y+particle_size, x:x+particle_size] = p["block"]

        frame = dust_frame
        frame_count += 1

        if frame_count > vanish_frames:
            snap_triggered = False

    cv2.imshow("Thanos Snap Effect", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
