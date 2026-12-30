\# GESTURE OS — AI Hand Gesture Control System



A real-time hand gesture control system that lets you interact with your Windows PC using a webcam.



Built with Python, MediaPipe, OpenCV and PySide6.



\## Features



\- Real-time hand tracking using MediaPipe.

\- Hand gesture recognition.

\- Smooth mouse movement.

\- Double-click and right-click.

\- Drag and drop.

\- Scroll control.

\- Windows system volume control.

\- Media play/pause.

\- Live camera feed.

\- FPS and latency monitoring.

\- System volume and gesture status display.

\- Interactive PySide6 dashboard.

\- Separate camera-processing thread.

\- Enable/disable gesture controls independently.



\## Gesture Controls



| Gesture | Action |

|---|---|

| Index Finger | Move cursor |

| Pinch and Release | Double-click |

| Pinch and Hold | Drag and drop |

| Peace Sign | Scroll |

| Thumbs Up | Increase volume |

| Thumbs Down | Decrease volume |

| Three Fingers | Play/pause media |

| Four Fingers | Right-click |

| Fist | Pause gesture actions |

| Open Palm | Resume gesture actions |



\## Technologies



\- Python 3.12

\- MediaPipe Tasks

\- OpenCV

\- PySide6

\- PyAutoGUI

\- Pycaw



\## Project Structure



```text

GestureControl/

├── modules/

│   ├── gesture\_recognition.py

│   ├── hand\_tracking.py

│   ├── media\_control.py

│   ├── mouse\_control.py

│   └── volume\_control.py

├── ui/

│   ├── camera\_worker.py

│   └── dashboard.py

├── assets/

│   └── ui/

├── hand\_landmarker.task

├── main.py

├── requirements.txt

└── .gitignore

```



\## Installation



\### 1. Clone the repository



```bash

git clone https://github.com/YOUR\_USERNAME/GestureControl.git

cd GestureControl

```



\### 2. Create a virtual environment



```bash

py -3.12 -m venv .venv

```



\### 3. Activate it



```cmd

.venv\\Scripts\\activate

```



\### 4. Install dependencies



```bash

python -m pip install -r requirements.txt

```



\### 5. Launch the dashboard



```bash

python -m ui.dashboard

```



\## How to Use



1\. Connect your webcam.

2\. Launch the dashboard.

3\. Click \*\*START SYSTEM\*\*.

4\. Click \*\*ENABLE CONTROLS\*\* to activate gesture actions.

5\. Show your hand in front of the webcam.

6\. Use the gestures listed above.

7\. Click \*\*PAUSE SYSTEM\*\* to pause camera processing.

8\. Click \*\*EXIT\*\* to close the application.



\## Requirements



\- Windows PC

\- Python 3.12 recommended

\- Webcam

\- Internet connection for initial dependency installation



The `hand\_landmarker.task` model file must be present in the project root.



\## Project Status



Developed as a personal learning project focused on computer vision, hand tracking, gesture recognition and human-computer interaction.

