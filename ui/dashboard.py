
import sys

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QVBoxLayout, QHBoxLayout, QFrame, QPushButton,
    QGridLayout
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap

from ui.camera_worker import CameraWorker


class StatusCard(QFrame):

    def __init__(self, title, value):
        super().__init__()

        self.setObjectName("StatusCard")

        layout = QVBoxLayout(self)

        self.title = QLabel(title)
        self.title.setObjectName("CardTitle")

        self.value = QLabel(value)
        self.value.setObjectName("CardValue")

        layout.addWidget(self.title)
        layout.addWidget(self.value)


class GestureDashboard(QMainWindow):

    def __init__(self):
        super().__init__()

        self.camera_worker = None
        self.is_paused = False
        self.controls_enabled = False

        self.setWindowTitle("GESTURE OS | V6")
        self.resize(1400, 850)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #07111F;
                color: #DDF8FF;
                font-family: 'Segoe UI';
            }

            QLabel#Title {
                color: #42DFFF;
                font-size: 27px;
                font-weight: bold;
                letter-spacing: 3px;
            }

            QLabel#Subtitle {
                color: #648BA8;
                font-size: 11px;
            }

            QFrame#Panel, QFrame#StatusCard {
                background-color: #0C1C2D;
                border: 1px solid #164966;
                border-radius: 12px;
            }

            QLabel#PanelTitle {
                color: #42DFFF;
                font-size: 15px;
                font-weight: bold;
            }

            QLabel#CardTitle {
                color: #779CB5;
                font-size: 11px;
            }

            QLabel#CardValue {
                color: #42DFFF;
                font-size: 23px;
                font-weight: bold;
            }

            QPushButton {
                background-color: #102A40;
                color: #42DFFF;
                border: 1px solid #1685A8;
                border-radius: 7px;
                padding: 10px 20px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #164966;
            }

            QPushButton:disabled {
                color: #527184;
                border-color: #294354;
            }
        """)

        self.setup_ui()

        self.start_button.clicked.connect(self.start_camera)
        self.pause_button.clicked.connect(self.pause_camera)
        self.controls_button.clicked.connect(self.toggle_controls)
        self.stop_button.clicked.connect(self.close)

    def setup_ui(self):

        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(24, 20, 24, 20)
        main_layout.setSpacing(18)

        header = QHBoxLayout()
        title_layout = QVBoxLayout()

        title = QLabel("GESTURE OS")
        title.setObjectName("Title")

        subtitle = QLabel("ADVANCED HAND GESTURE CONTROL SYSTEM")
        subtitle.setObjectName("Subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        self.system_status = QLabel("● SYSTEM READY")
        self.system_status.setStyleSheet(
            "color: #42E6A4; font-weight: bold;"
        )

        header.addLayout(title_layout)
        header.addStretch()
        header.addWidget(self.system_status)

        main_layout.addLayout(header)

        cards_layout = QGridLayout()
        cards_layout.setSpacing(14)

        self.hand_card = StatusCard("HAND TRACKING", "STANDBY")
        self.gesture_card = StatusCard("GESTURE ENGINE", "READY")
        self.fps_card = StatusCard("FRAME RATE", "-- FPS")
        self.latency_card = StatusCard("LATENCY", "-- ms")
        self.volume_card = StatusCard("SYSTEM VOLUME", "--%")

        cards = [
            self.hand_card,
            self.gesture_card,
            self.fps_card,
            self.latency_card,
            self.volume_card
        ]

        for index, card in enumerate(cards):
            cards_layout.addWidget(card, 0, index)

        main_layout.addLayout(cards_layout)

        content = QHBoxLayout()
        content.setSpacing(16)

        camera_panel = QFrame()
        camera_panel.setObjectName("Panel")

        camera_layout = QVBoxLayout(camera_panel)

        camera_title = QLabel("LIVE CAMERA FEED")
        camera_title.setObjectName("PanelTitle")

        self.camera_view = QLabel("CAMERA FEED WILL APPEAR HERE")
        self.camera_view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_view.setMinimumSize(500, 350)

        self.camera_view.setStyleSheet("""
            background-color: #030A12;
            border: 1px dashed #1685A8;
            color: #477A96;
            font-size: 16px;
        """)

        camera_layout.addWidget(camera_title)
        camera_layout.addWidget(self.camera_view, 1)

        right_panel = QFrame()
        right_panel.setObjectName("Panel")

        right_layout = QVBoxLayout(right_panel)

        gesture_title = QLabel("GESTURE MONITOR")
        gesture_title.setObjectName("PanelTitle")

        self.current_gesture = QLabel("NO GESTURE")
        self.current_gesture.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.current_gesture.setStyleSheet("""
            color: #42DFFF;
            font-size: 22px;
            font-weight: bold;
            padding: 30px 5px;
        """)

        activity_title = QLabel("ACTIVITY LOG")
        activity_title.setObjectName("PanelTitle")

        self.activity_log = QLabel(
            "System initialized.\nWaiting for gesture input..."
        )

        self.activity_log.setWordWrap(True)
        self.activity_log.setStyleSheet(
            "color: #83AFC8; padding: 10px;"
        )

        right_layout.addWidget(gesture_title)
        right_layout.addWidget(self.current_gesture)
        right_layout.addSpacing(20)
        right_layout.addWidget(activity_title)
        right_layout.addWidget(self.activity_log, 1)

        content.addWidget(camera_panel, 3)
        content.addWidget(right_panel, 1)

        main_layout.addLayout(content, 1)

        controls = QHBoxLayout()

        self.start_button = QPushButton("START SYSTEM")
        self.pause_button = QPushButton("PAUSE SYSTEM")
        self.controls_button = QPushButton("ENABLE CONTROLS")
        self.stop_button = QPushButton("EXIT")

        self.pause_button.setEnabled(False)
        self.controls_button.setEnabled(False)

        controls.addWidget(self.start_button)
        controls.addWidget(self.pause_button)
        controls.addWidget(self.controls_button)
        controls.addStretch()
        controls.addWidget(self.stop_button)

        main_layout.addLayout(controls)

    def start_camera(self):

        if self.camera_worker is not None:
            if self.camera_worker.isRunning():
                return

        self.camera_worker = CameraWorker()

        self.camera_worker.frame_ready.connect(self.update_camera)
        self.camera_worker.status_changed.connect(self.update_status)

        self.camera_worker.fps_changed.connect(
            self.fps_card.value.setText
        )

        self.camera_worker.latency_changed.connect(
            self.latency_card.value.setText
        )

        self.camera_worker.gesture_changed.connect(
            self.update_gesture
        )

        self.camera_worker.volume_changed.connect(
            self.volume_card.value.setText
        )

        self.camera_worker.control_status_changed.connect(
            self.update_control_status
        )

        self.camera_worker.start()

        self.is_paused = False
        self.controls_enabled = False

        self.start_button.setEnabled(False)
        self.pause_button.setEnabled(True)
        self.controls_button.setEnabled(True)

        self.pause_button.setText("PAUSE SYSTEM")
        self.controls_button.setText("ENABLE CONTROLS")

        self.system_status.setText("● CAMERA STARTING")

        self.hand_card.value.setText("SEARCHING")
        self.gesture_card.value.setText("ACTIVE")

        self.activity_log.setText(
            "Camera started. Gesture controls are disabled."
        )

    def update_camera(self, image):

        pixmap = QPixmap.fromImage(image)

        self.camera_view.setPixmap(
            pixmap.scaled(
                self.camera_view.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
        )

    def update_status(self, status):

        self.system_status.setText("● " + str(status))
        self.hand_card.value.setText(str(status).upper())

    def update_gesture(self, gesture):

        gesture_text = str(gesture)

        self.current_gesture.setText(gesture_text)
        self.gesture_card.value.setText(gesture_text.upper())

    def update_control_status(self, status):

        self.activity_log.setText(str(status))

    def toggle_controls(self):

        if self.camera_worker is None:
            return

        if not self.camera_worker.isRunning():
            return

        self.controls_enabled = not self.controls_enabled

        self.camera_worker.set_controls_enabled(
            self.controls_enabled
        )

        self.controls_button.setText(
            "DISABLE CONTROLS"
            if self.controls_enabled
            else "ENABLE CONTROLS"
        )

    def pause_camera(self):

        if self.camera_worker is None:
            return

        if not self.camera_worker.isRunning():
            return

        self.is_paused = not self.is_paused

        self.camera_worker.set_paused(self.is_paused)

        self.pause_button.setText(
            "RESUME SYSTEM"
            if self.is_paused
            else "PAUSE SYSTEM"
        )

        self.system_status.setText(
            "● SYSTEM PAUSED"
            if self.is_paused
            else "● SYSTEM RUNNING"
        )

    def closeEvent(self, event):

        if self.camera_worker is not None:
            if self.camera_worker.isRunning():
                self.camera_worker.stop()

        event.accept()


def run_dashboard():

    app = QApplication.instance()

    if app is None:
        app = QApplication(sys.argv)

    window = GestureDashboard()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(run_dashboard())
