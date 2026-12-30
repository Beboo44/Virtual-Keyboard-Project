# Virtual On-Screen Keyboard Typing

A real-time computer vision application that lets users type on a virtual keyboard using only hand gestures in front of a webcam. Built with **OpenCV**, **MediaPipe Tasks** (`HandLandmarker` and `GestureRecognizer`), and **Streamlit (`streamlit-webrtc`)**, it runs both as a local full-screen desktop app and as a browser-based web app.

## Features

- **Real-Time Hand & Gesture Tracking:** Uses MediaPipe `HandLandmarker` and `GestureRecognizer` in `VIDEO` mode with separate sequential timestamp counters.
- **Dynamic Full-Screen Keyboard:** Automatically computes and caches key bounding boxes `(x, y, w, h)` scaled to the active frame resolution (`1280×720`, `640×480`, or browser WebRTC stream dimensions), supporting `A–Z`, `SPACE`, `BACKSPACE`, and `ENTER`.
- **Scale-Invariant Pinch-to-Click:** Normalizes the 2D Euclidean distance between the index fingertip (`8`) and thumb tip (`4`) by the palm scale (wrist `0` to middle MCP `9`). A click triggers when `pinch_dist / hand_scale < 0.35`, ensuring consistent accuracy regardless of distance from the camera.
- **Anti-Spam Click & Gesture Guards:** Uses rising-edge state tracking (`was_pinching` and `last_gesture`) so holding a pinch or gesture triggers the action only once.
- **Gesture Controls (Streamlit App):**
  - **Pinch (Index + Thumb):** Click the hovered key.
  - **Thumbs Down (`Thumb_Down`):** Clear the typed text buffer.
  - **Thumbs Up (`Thumb_Up`):** Stop the video stream and display the typed text in the UI.
- **Thread-Safe Streamlit Integration:** Uses a shared plain Python dictionary with `threading.Lock` so typed text persists in the UI even after the WebRTC stream stops, avoiding Streamlit `NoSessionContext` background-thread crashes.

## Live Demo

- **Deployed App:** _Paste your Streamlit Community Cloud URL here (`https://<your-app>.streamlit.app`)_

## Dataset Used

No custom dataset is required. This project uses Google's pretrained MediaPipe task models:

- `hand_landmarker.task` (21 hand landmarks)
- `gesture_recognizer.task` (static hand gesture classification)

## Project Structure

```text
project_root/
├── app.py                  # Streamlit + streamlit-webrtc entry point (Cloud & local web)
├── main.py                 # Local full-screen OpenCV entry point
├── CameraStream.py         # Webcam capture handler (uses cv2.CAP_DSHOW on Windows)
├── Frame_Processing.py     # MediapipeProcessing class, gesture detection & pinch math
├── Keyboard.py             # VirtualKeyboard layout, hit-testing & rendering
├── hand_landmarker.task    # Pretrained MediaPipe HandLandmarker model
├── gesture_recognizer.task # Pretrained MediaPipe GestureRecognizer model
├── requirements.txt        # Python dependencies (uses opencv-python-headless)
├── README.md               # Project documentation
└── .gitignore              # Ignored files (e.g., __pycache__, .venv)
```
