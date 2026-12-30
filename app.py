import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

import threading
import cv2
import av
import streamlit as st
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase, RTCConfiguration

from Frame_Processing import MediapipeProcessing
from Keyboard import VirtualKeyboard

st.set_page_config(page_title="Virtual On-Screen Keyboard", layout="wide")
st.title("Virtual On-Screen Keyboard")
st.caption(
    "Pinch thumb + index to type  |  "
    "Thumbs Up to stop & display text  |  "
    "Thumbs Down to clear text"
)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "hand_landmarker.task")
GESTURE_MODEL_PATH = os.path.join(BASE_DIR, "gesture_recognizer.task")


RTC_CONFIG = RTCConfiguration(
    {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
)

if "shared" not in st.session_state:
    st.session_state["shared"] = {
        "text": "",
        "stop_requested": False,
        "status": "",
        "lock": threading.Lock(),
    }

shared = st.session_state["shared"]


class VirtualKeyboardProcessor(VideoProcessorBase):
    def __init__(self, shared_state: dict):
        self.processor = MediapipeProcessing(MODEL_PATH, GESTURE_MODEL_PATH)
        self.keyboard = None
        self._kb_size = None
        self.shared = shared_state
        self.last_gesture = None

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        img = frame.to_ndarray(format="bgr24")
        img = cv2.flip(img, 1)

        h, w, _ = img.shape
        if self.keyboard is None or (w, h) != self._kb_size:
            self.keyboard = VirtualKeyboard(w, h)
            with self.shared["lock"]:
                self.keyboard.text = self.shared["text"]
            self._kb_size = (w, h)

        gesture_result = self.processor.detect_gesture(img)
        current_gesture = None
        if gesture_result.gestures:
            top = gesture_result.gestures[0][0]
            if top.score >= 0.65:
                current_gesture = top.category_name

        if current_gesture != self.last_gesture:
            if current_gesture == "Thumb_Up":
                with self.shared["lock"]:
                    self.shared["text"] = self.keyboard.text
                    self.shared["stop_requested"] = True
                    self.shared["status"] = "Stopped via Thumbs Up"
            elif current_gesture == "Thumb_Down":
                self.keyboard.text = ""
                with self.shared["lock"]:
                    self.shared["text"] = ""
                    self.shared["status"] = "Cleared via Thumbs Down"
            self.last_gesture = current_gesture

        with self.shared["lock"]:
            stopped = self.shared["stop_requested"]

        if not stopped:
            pointer, is_clicking = self.processor.pointer(img)

            if pointer is not None:
                cursor_color = (0, 255, 0) if is_clicking else (0, 255, 255)
                cv2.circle(img, (int(pointer[0]), int(pointer[1])), 8, cursor_color, -1)

            img = self.keyboard.draw(img, pointer, is_clicking)

            with self.shared["lock"]:
                self.shared["text"] = self.keyboard.text

        cv2.rectangle(img, (20, 15), (w - 20, 65), (40, 40, 45), -1)
        cv2.rectangle(img, (20, 15), (w - 20, 65), (200, 200, 200), 2)
        cv2.putText(
            img,
            self.keyboard.text[-40:],
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        if current_gesture:
            cv2.putText(
                img,
                f"Gesture: {current_gesture}",
                (25, 95),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2,
                cv2.LINE_AA,
            )

        return av.VideoFrame.from_ndarray(img, format="bgr24")


with shared["lock"]:
    should_stop = shared["stop_requested"]
    current_text = shared["text"]
    status_msg = shared["status"]

ctx = webrtc_streamer(
    key="virtual-keyboard",
    video_processor_factory=lambda: VirtualKeyboardProcessor(shared),
    rtc_configuration=RTC_CONFIG,
    media_stream_constraints={"video": True, "audio": False},
    desired_playing_state=False if should_stop else None,
    async_processing=True,
)

if should_stop and not ctx.state.playing:
    with shared["lock"]:
        shared["stop_requested"] = False

if status_msg:
    st.info(status_msg)

st.subheader("Typed Text")
st.text_area(
    label="Output",
    value=current_text,
    height=150,
    placeholder="Your typed text will appear here...",
    label_visibility="collapsed",
)

if st.button("Clear Text"):
    with shared["lock"]:
        shared["text"] = ""
        shared["status"] = ""
    if ctx.video_processor and ctx.video_processor.keyboard:
        ctx.video_processor.keyboard.text = ""
    st.rerun()
