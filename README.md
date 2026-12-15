# GestureLab

A Python program that recognizes hand gestures with the webcam and uses them to
control a **simulated hand** on screen, with one virtual servo per finger
(5 servos, from 0° to 180°). Everything runs on the computer, without real
servos.

## What it does

1. OpenCV reads the image from the webcam.
2. MediaPipe locates the 21 points (*landmarks*) of the hand.
3. `math` is used to measure how bent each finger is, and its servo moves.
4. The simulated 3D hand (PyBullet, shown with OpenCV) copies the posture.
5. If a gesture stays stable, the servos go to a fixed pose.
6. Every stable gesture is saved with its time in a CSV file.

Gesture recognition is custom code, based on distances between the points of
the hand. MediaPipe is only used to locate those points.

## Gestures

| Gesture | How to do it |
| --- | --- |
| Open hand | all five fingers extended |
| Fist | fingers closed |
| Pinch | thumb and index together, with the other three fingers extended |

A gesture is considered stable when it repeats for 5 frames in a row.

## Installation

Tested on macOS (Apple Silicon) with Python 3.12.

```bash
git clone https://github.com/MarLon-MV/GestureLab.git
cd GestureLab
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The MediaPipe model (`models/hand_landmarker.task`) is already included in the
repository. On macOS you have to give camera permission to the terminal or to
VS Code.

On macOS, `pybullet` is compiled during installation. If it fails, use:

```bash
CFLAGS="-Dfdopen=fdopen" pip install -r requirements.txt
```

## Usage

```bash
python src/main.py
```

Two windows open: the camera and the simulated hand. To quit, press `q` in the
camera window or close the hand window. If a window does not show up, look for
it with Cmd+Tab.

To see the chart of how many times each gesture was used:

```bash
python src/chart.py
```

## Configuration

The `src/config.json` file can be edited without touching the code:

- `servos`: limits of each servo (`min_angle`, `max_angle`) and calibration of
  each finger (`straight` and `bent`: the angle measured with the finger
  stretched and closed). If a simulated finger does not close completely, lower
  its `bent` value.
- `gestures`: the angle of each servo for each gesture.

## Log

Gestures are saved in `data/log.csv` with these columns:
`time, gesture, thumb, index, middle, ring, pinky`.

## Structure

| File | Content |
| --- | --- |
| `src/main.py` | main loop: camera, detection, servos and windows |
| `src/gestures.py` | `Gesture` base class and one derived class per gesture |
| `src/stabilizer.py` | accepts a gesture only if it repeats (`deque`) |
| `src/angles.py` | angle of each finger and calibration |
| `src/actuators.py` | `Actuator` base class, `ServoActuator` and servo creation |
| `src/hand_3d.py` | drawing of the 3D hand (`Hand3D`) and the servo bars |
| `src/config.json` | servo limits, calibration and pose of each gesture |
| `src/config_loader.py` | reading of `config.json` |
| `src/logger.py` | writing of the CSV |
| `src/chart.py` | chart with pandas and matplotlib |

## Common errors

The program shows a message and exits if it cannot load `config.json`, the
MediaPipe model or the 3D model, if `config.json` is missing data for any
finger, or if the camera cannot be opened. If a gesture has no valid pose in
`config.json`, it shows a message and keeps running.

## Credits

The 3D hand model (`models/handbot/`) is by Devashish Harsh, from the
[OpenCV-HandBot](https://github.com/DevashishHarsh/OpenCV-HandBot) project,
under the MIT license (included in `models/handbot/LICENSE`).

Only the 3D model is used from that project. The code that connects it to the
servos (`src/hand_3d.py`) belongs to GestureLab.
