
import cv2
import mediapipe as mp
import time

class HandTracker:
    def __init__(self):
        BaseOptions = mp.tasks.BaseOptions
        Vision = mp.tasks.vision

        options = Vision.HandLandmarkerOptions(
            base_options=BaseOptions(
                model_asset_path="hand_landmarker.task"
            ),
            running_mode=Vision.RunningMode.VIDEO,
            num_hands=1,
            min_hand_detection_confidence=0.6,
            min_tracking_confidence=0.6
        )

        self.detector = Vision.HandLandmarker.create_from_options(options)
        self.last_timestamp = 0

    def detect(self, frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb
        )

        timestamp = max(
            int(time.monotonic() * 1000),
            self.last_timestamp + 1
        )
        self.last_timestamp = timestamp

        return self.detector.detect_for_video(image, timestamp)

    def close(self):
        self.detector.close()
