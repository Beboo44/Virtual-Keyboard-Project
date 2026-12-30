import cv2
import math
import mediapipe as mp

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode
GestureRecognizer = mp.tasks.vision.GestureRecognizer
GestureRecognizerOptions = mp.tasks.vision.GestureRecognizerOptions


def euclidean(p1, p2, w, h):
    return math.hypot((p2.x - p1.x) * w, (p2.y - p1.y) * h)


class MediapipeProcessing:
    def __init__(self, asset_path: str, gesture_asset_path: str = "gesture_recognizer.task", num_hands: int = 2):
        options = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=asset_path),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=num_hands,
        )
        options2 = GestureRecognizerOptions(
            base_options=BaseOptions(model_asset_path=gesture_asset_path),
            running_mode=VisionRunningMode.VIDEO,
            num_hands=num_hands,
        )
        self.landmarker = HandLandmarker.create_from_options(options)
        self.recognizer = GestureRecognizer.create_from_options(options2)
        self.landmarker_ts = 0
        self.recognizer_ts = 0

    def detect(self, frame):
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(data=image, image_format=mp.ImageFormat.SRGB)
        result = self.landmarker.detect_for_video(mp_image, self.landmarker_ts)
        self.landmarker_ts += 1
        return result

    def detect_gesture(self, frame):
        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(data=image, image_format=mp.ImageFormat.SRGB)
        result = self.recognizer.recognize_for_video(mp_image, self.recognizer_ts)
        self.recognizer_ts += 1
        return result

    def pointer(self, frame):
        hands_info = self.detect(frame).hand_landmarks
        if not hands_info:
            return None, False

        h, w, _ = frame.shape

        thumb_tip = hands_info[0][4]
        index_tip = hands_info[0][8]
        middle_mcp = hands_info[0][9]
        wrist = hands_info[0][0]

        pinch_dist = euclidean(index_tip, thumb_tip, w, h)
        hand_scale = euclidean(wrist, middle_mcp, w, h)
        is_pinching = (hand_scale > 0) and (pinch_dist / hand_scale < 0.35)

        return (index_tip.x * w, index_tip.y * h), is_pinching

    def close(self):
        self.landmarker.close()
        self.recognizer.close()
