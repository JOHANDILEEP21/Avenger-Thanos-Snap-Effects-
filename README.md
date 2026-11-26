# 🫰 Thanos Snap – Avengers Dusting Effect

## Overview

**Thanos Snap** is a computer vision project that recreates the iconic disintegration effect inspired by *Avengers: Infinity War*. Using a webcam, the application captures the background, detects a person, recognizes a finger-snapping gesture, and makes the person gradually disintegrate into dust particles, revealing the previously captured background.

The project combines real-time computer vision, hand gesture recognition, image processing, particle animation, and sound effects to create an interactive visual experience.

## Features

- **Background Capture:** Captures the environment for 5 seconds before the effect begins.
- **Person Detection:** Detects foreground objects/person using background subtraction.
- **Hand Gesture Recognition:** Uses hand landmarks to detect the snapping gesture.
- **Infinity Stones Overlay:** Adds an Infinity Stones visual overlay to the detected hand.
- **Dust Disintegration Effect:** Simulates the person dissolving into scattered particles.
- **Background Restoration:** Reveals the original background as the person vanishes.
- **Sound Effects:** Plays a cinematic snap sound and dust-disintegration audio.

## Technologies Used

- Python
- OpenCV
- MediaPipe
- NumPy
- Pygame

## Installation

Install the required Python packages:

```bash
pip install opencv-python mediapipe numpy pygame
```

## Project Structure

```text
Thanos_snapping/
│
├── Avengers_effects.py
├── stones.png
├── snap.mp3
├── dust.mp3
└── README.md
```

## How to Run

1. Place the required image and audio assets in the project directory.
2. Connect or enable your webcam.
3. Run the application:

```bash
python Avengers_effects.py
```

4. Stay out of the camera frame while the application captures the background for 5 seconds.
5. Enter the frame and perform the snapping gesture.
6. Watch the person disintegrate into dust particles, revealing the captured background.

Press **ESC** to exit the application.

## How It Works

1. **Background Capture:** Multiple frames are captured during the initial 5-second period, and a median background image is generated.
2. **Hand Tracking:** MediaPipe detects hand landmarks in the webcam feed.
3. **Gesture Recognition:** The distance between selected finger landmarks is used to identify the snapping gesture.
4. **Foreground Extraction:** The current frame is compared with the captured background to identify foreground regions.
5. **Particle Generation:** Foreground image regions are divided into small blocks that act as dust particles.
6. **Particle Animation:** Particles move with randomized velocities and simulated gravity.
7. **Disintegration:** As the particles scatter, the captured background is progressively revealed.
8. **Audio Playback:** Snap and dust sound effects are triggered to enhance the cinematic experience.

## Assets

The application requires the following assets:

| Asset | Description |
|---|---|
| `stones.png` | Transparent Infinity Stones overlay |
| `snap.mp3` | Finger snap sound effect |
| `dust.mp3` | Dust disintegration sound effect |

Ensure all assets are placed in the project directory before running the application.

## Controls

| Control | Action |
|---|---|
| Finger snap gesture | Trigger the dusting effect |
| `ESC` | Exit the application |

## Future Improvements

- Improve snap recognition using finger movement over time rather than static finger distance.
- Implement more accurate person segmentation using AI-based segmentation models.
- Add realistic dust particles with color variation, glow, turbulence, and wind effects.
- Improve Infinity Stones positioning and tracking using hand orientation.
- Add cinematic lighting, particle trails, and sound synchronization.
- Support multiple people and different camera backgrounds.

## Disclaimer

This is an experimental computer vision project developed for educational and entertainment purposes. The visual effect is inspired by the fictional Thanos snap from the Marvel Cinematic Universe and is not affiliated with or endorsed by Marvel.

---

**Project:** Thanos Snap – Avengers Dusting Effect  
**Category:** Computer Vision / AI / Image Processing / Gesture Recognition
