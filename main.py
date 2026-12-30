
import cv2
import time
from collections import deque, Counter

from modules.hand_tracking import HandTracker
from modules.gesture_recognition import recognize
from modules.mouse_control import MouseController
from modules.volume_control import VolumeController
from modules.media_control import MediaController

CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720

GESTURE_DELAY = 0.8
SCROLL_DELAY = 0.35
VOLUME_DELAY = 0.3
DRAG_HOLD_TIME = 0.5

tracker = HandTracker()
mouse = MouseController()
volume = VolumeController()
media = MediaController()

cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

history = deque(maxlen=7)

active = True

last_action = 0
last_scroll = 0
last_volume = 0

pinch_started = None
drag_started = False

previous_frame = time.time()

print("GESTURE CONTROL V5 STARTED")
print("FIST = PAUSE | OPEN PALM = RESUME")
print("Q / ESC = EXIT")

try:
    while cap.isOpened():

        success, frame = cap.read()

        if not success:
            print("Camera not detected.")
            break

        frame = cv2.flip(frame, 1)
        result = tracker.detect(frame)

        gesture = "NO HAND"
        stable_gesture = "NO HAND"
        now = time.monotonic()

        if result.hand_landmarks:

            hand = result.hand_landmarks[0]
            h, w, _ = frame.shape

            for point in hand:
                x = int(point.x * w)
                y = int(point.y * h)

                cv2.circle(
                    frame, (x, y), 4,
                    (255, 220, 0), -1
                )

            gesture = recognize(hand)
            history.append(gesture)

            stable_gesture = Counter(
                history
            ).most_common(1)[0][0]

            # PAUSE / RESUME
            if stable_gesture == "FIST":
                active = False

            elif stable_gesture == "OPEN PALM":
                active = True

            # DRAG AND DROP / DOUBLE CLICK
            if active and stable_gesture == "PINCH":

                if pinch_started is None:
                    pinch_started = now

                if now - pinch_started >= DRAG_HOLD_TIME:
                    mouse.start_drag()
                    mouse.move(hand)
                    drag_started = True

            else:

                if pinch_started is not None:

                    if drag_started:
                        mouse.stop_drag()

                    elif active:
                        if now - last_action > GESTURE_DELAY:
                            mouse.double_click()
                            last_action = now

                    pinch_started = None
                    drag_started = False

            # OTHER CONTROLS
            if active and not drag_started:

                if stable_gesture == "INDEX":
                    mouse.move(hand)

                elif stable_gesture == "PEACE":
                    if now - last_scroll > SCROLL_DELAY:

                        if hand[8].y < 0.35:
                            mouse.scroll(3)

                        elif hand[8].y > 0.65:
                            mouse.scroll(-3)

                        last_scroll = now

                elif stable_gesture == "THUMBS UP":
                    if now - last_volume > VOLUME_DELAY:
                        volume.change(0.03)
                        last_volume = now

                elif stable_gesture == "THUMBS DOWN":
                    if now - last_volume > VOLUME_DELAY:
                        volume.change(-0.03)
                        last_volume = now

                elif stable_gesture == "THREE FINGERS":
                    if now - last_action > 1.0:
                        media.play_pause()
                        last_action = now

                elif stable_gesture == "FOUR FINGERS":
                    if now - last_action > GESTURE_DELAY:
                        mouse.right_click()
                        last_action = now

        else:
            history.clear()

            # Release an active drag if the hand disappears
            if drag_started:
                mouse.stop_drag()

            pinch_started = None
            drag_started = False

        # FPS
        current_time = time.time()
        fps = 1 / max(
            current_time - previous_frame,
            0.001
        )
        previous_frame = current_time

        # HUD
        overlay = frame.copy()

        cv2.rectangle(
            overlay, (0, 0),
            (frame.shape[1], 165),
            (15, 20, 35), -1
        )

        cv2.addWeighted(
            overlay, 0.75,
            frame, 0.25, 0, frame
        )

        color = (0, 255, 120) if active else (0, 80, 255)

        cv2.putText(
            frame, "GESTURE CONTROL // V5",
            (25, 35), cv2.FONT_HERSHEY_DUPLEX,
            0.8, (255, 220, 0), 2
        )

        cv2.putText(
            frame, f"GESTURE: {stable_gesture}",
            (25, 80), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 255), 2
        )

        cv2.putText(
            frame, f"SYSTEM: {'ACTIVE' if active else 'PAUSED'}",
            (25, 120), cv2.FONT_HERSHEY_SIMPLEX,
            0.7, color, 2
        )

        cv2.putText(
            frame, f"FPS: {fps:.1f}",
            (frame.shape[1] - 180, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (0, 255, 255), 2
        )

        cv2.putText(
            frame, f"VOLUME: {volume.get_volume()}%",
            (frame.shape[1] - 250, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 255), 2
        )

        cv2.putText(
            frame, "Q / ESC : EXIT",
            (frame.shape[1] - 250, 120),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55, (255, 255, 255), 1
        )

        cv2.imshow("AI GESTURE CONTROL V5", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('q') or key == 27:
            break

finally:
    if mouse.dragging:
        mouse.stop_drag()

    cap.release()
    tracker.close()
    cv2.destroyAllWindows()

print("GESTURE CONTROL STOPPED")
