
import cv2
import time

from collections import deque, Counter

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage

from modules.hand_tracking import HandTracker
from modules.gesture_recognition import recognize
from modules.mouse_control import MouseController
from modules.volume_control import VolumeController
from modules.media_control import MediaController


CONNECTIONS = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (5, 9), (9, 10), (10, 11), (11, 12),
    (9, 13), (13, 14), (14, 15), (15, 16),
    (13, 17), (17, 18), (18, 19), (19, 20),
    (0, 17)
]

GESTURE_DELAY = 0.8
SCROLL_DELAY = 0.35
VOLUME_DELAY = 0.3
DRAG_HOLD_TIME = 0.5


class CameraWorker(QThread):

    frame_ready = Signal(QImage)
    status_changed = Signal(str)
    fps_changed = Signal(str)
    gesture_changed = Signal(str)
    latency_changed = Signal(str)
    volume_changed = Signal(str)
    control_status_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.running = False
        self.paused = False

        # Master switch: OFF by default
        self.controls_enabled = False
        self.gesture_active = True

        self.mouse = MouseController()
        self.volume = VolumeController()
        self.media = MediaController()

        self.history = deque(maxlen=7)

        self.last_action = 0
        self.last_scroll = 0
        self.last_volume = 0

        self.pinch_started = None
        self.drag_started = False

        self.previous_gesture = "NO HAND"

    def set_controls_enabled(self, state):

        self.controls_enabled = bool(state)

        if not self.controls_enabled:
            self.release_drag()

        self.control_status_changed.emit(
            "CONTROLS ENABLED"
            if self.controls_enabled
            else "CONTROLS DISABLED"
        )

    def set_paused(self, state):
        self.paused = bool(state)

        if self.paused:
            self.release_drag()

    def release_drag(self):

        if self.drag_started:
            self.mouse.stop_drag()

        self.drag_started = False
        self.pinch_started = None

    def process_gesture(self, hand, gesture, now):

        self.history.append(gesture)

        stable = Counter(self.history).most_common(1)[0][0]

        # Fist pauses gesture actions.
        # Open palm resumes them.
        if stable == "FIST" and self.gesture_active:
            self.gesture_active = False
            self.release_drag()

        elif stable == "OPEN PALM" and not self.gesture_active:
            self.gesture_active = True

        if not self.controls_enabled:
            self.release_drag()
            return stable

        if not self.gesture_active:
            self.release_drag()
            return stable

        # Pinch: hold to drag, release for double-click.
        if stable == "PINCH":

            if self.pinch_started is None:
                self.pinch_started = now

            if now - self.pinch_started >= DRAG_HOLD_TIME:
                self.mouse.start_drag()
                self.mouse.move(hand)
                self.drag_started = True

        else:

            if self.pinch_started is not None:

                if self.drag_started:
                    self.mouse.stop_drag()

                elif now - self.last_action > GESTURE_DELAY:
                    self.mouse.double_click()
                    self.last_action = now

                self.pinch_started = None
                self.drag_started = False

        # Other gesture actions
        if not self.drag_started:

            if stable == "INDEX":
                self.mouse.move(hand)

            elif stable == "PEACE":
                if now - self.last_scroll > SCROLL_DELAY:

                    if hand[8].y < 0.35:
                        self.mouse.scroll(3)

                    elif hand[8].y > 0.65:
                        self.mouse.scroll(-3)

                    self.last_scroll = now

            elif stable == "THUMBS UP":
                if now - self.last_volume > VOLUME_DELAY:
                    self.volume.change(0.03)
                    self.last_volume = now

            elif stable == "THUMBS DOWN":
                if now - self.last_volume > VOLUME_DELAY:
                    self.volume.change(-0.03)
                    self.last_volume = now

            elif stable == "THREE FINGERS":
                if now - self.last_action > 1.0:
                    self.media.play_pause()
                    self.last_action = now

            elif stable == "FOUR FINGERS":
                if now - self.last_action > GESTURE_DELAY:
                    self.mouse.right_click()
                    self.last_action = now

        return stable

    def run(self):

        self.running = True

        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            self.status_changed.emit("CAMERA ERROR")
            self.running = False
            return

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        tracker = None

        frame_count = 0
        fps_start = time.perf_counter()

        try:

            tracker = HandTracker()

            self.status_changed.emit("CAMERA ACTIVE")
            self.volume_changed.emit(
                f"{self.volume.get_volume()}%"
            )

            while self.running:

                if self.paused:
                    time.sleep(0.05)
                    continue

                frame_start = time.perf_counter()

                success, frame = cap.read()

                if not success:
                    self.status_changed.emit("FRAME ERROR")
                    time.sleep(0.01)
                    continue

                frame = cv2.flip(frame, 1)

                result = tracker.detect(frame)

                height, width, _ = frame.shape

                if result.hand_landmarks:

                    hand = result.hand_landmarks[0]

                    gesture = recognize(hand)

                    stable = self.process_gesture(
                        hand,
                        gesture,
                        time.monotonic()
                    )

                    self.gesture_changed.emit(stable)

                    points = []

                    for landmark in hand:

                        x = int(landmark.x * width)
                        y = int(landmark.y * height)

                        points.append((x, y))

                    for start, end in CONNECTIONS:

                        cv2.line(
                            frame,
                            points[start],
                            points[end],
                            (255, 210, 40),
                            2
                        )

                    for x, y in points:

                        cv2.circle(
                            frame,
                            (x, y),
                            5,
                            (255, 255, 255),
                            -1
                        )

                        cv2.circle(
                            frame,
                            (x, y),
                            8,
                            (255, 180, 30),
                            1
                        )

                    cv2.putText(
                        frame,
                        stable,
                        (30, 50),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        1,
                        (40, 220, 255),
                        2
                    )

                    self.status_changed.emit("HAND DETECTED")

                else:

                    self.history.clear()
                    self.gesture_changed.emit("NO HAND DETECTED")
                    self.status_changed.emit("CAMERA ACTIVE")

                    self.release_drag()

                # FPS
                frame_count += 1
                elapsed = time.perf_counter() - fps_start

                if elapsed >= 1:

                    fps = frame_count / elapsed

                    self.fps_changed.emit(f"{fps:.1f} FPS")

                    frame_count = 0
                    fps_start = time.perf_counter()

                # Latency
                latency = (
                    time.perf_counter() - frame_start
                ) * 1000

                self.latency_changed.emit(
                    f"{latency:.1f} ms"
                )

                self.volume_changed.emit(
                    f"{self.volume.get_volume()}%"
                )

                # Convert frame for dashboard
                rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                image = QImage(
                    rgb.data,
                    width,
                    height,
                    rgb.strides[0],
                    QImage.Format.Format_RGB888
                ).copy()

                self.frame_ready.emit(image)

        except Exception as error:

            self.status_changed.emit(
                f"ERROR: {error}"
            )

        finally:

            self.release_drag()

            if tracker is not None:
                tracker.close()

            cap.release()

            self.running = False
            self.status_changed.emit("CAMERA OFFLINE")

    def stop(self):

        self.running = False
        self.wait()
