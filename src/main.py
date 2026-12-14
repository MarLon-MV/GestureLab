import json
import os

import cv2
import mediapipe as mp
import pybullet as p
import pygame
from mediapipe.tasks.python import BaseOptions
from mediapipe.tasks.python import vision

from gestures import OpenHandGesture, FistGesture, PinchGesture
from stabilizer import Stabilizer
from angles import calculate_servo_angles, calibrate, ANGLE_POINTS
from config_loader import load_config, CONFIG_PATH
from actuators import create_servos
from hand_3d import Hand3D
from logger import log_gesture, CSV_PATH

# Full path of the model, wherever the program is run from
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(PROJECT_DIR, "models", "hand_landmarker.task")


def create_detector():

    vision_options = vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=MODEL_PATH),
        num_hands=1
    )

    vision_detector = vision.HandLandmarker.create_from_options(vision_options)
    return vision_detector


def draw_hand(frame, landmarks):
    # shape returns (height, width, channels); we keep the first two
    height, width = frame.shape[:2]

    for point in landmarks:
        x = int(point.x * width)
        y = int(point.y * height)

        cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)


def main():

    # Files first: if something is missing, exit before opening the camera
    try:
        config = load_config(CONFIG_PATH)
        # Checks that all the data of every finger is there
        for finger in ANGLE_POINTS:
            data = config["servos"][finger]
            for field in ["min_angle", "max_angle", "straight", "bent"]:
                if field not in data:
                    raise KeyError(field)
        servos = create_servos(config)
        detector = create_detector()
        hand_3d = Hand3D()
    except FileNotFoundError as error:
        print("A file is missing:", error)
        return
    except json.JSONDecodeError as error:
        print("config.json is badly written:", error)
        return
    except KeyError as error:
        print("Data is missing in config.json:", error)
        return
    except RuntimeError as error:
        print("The model could not be loaded:", error)
        return
    except p.error as error:
        print("The 3D model could not be loaded:", error)
        return

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("The camera could not be opened.")
        detector.close()
        return

    # Pinch goes first: with 3 fingers extended it can also count 5 fingers
    # and OpenHandGesture would hide it
    gestures = [PinchGesture(), FistGesture(), OpenHandGesture()]
    stabilizer = Stabilizer()
    # pygame window and one servo per finger
    pygame.init()
    screen = pygame.display.set_mode((600, 500))
    pygame.display.set_caption("Simulated hand")
    should_quit = False
    last_gesture = None

    while True:

        ok, frame = camera.read()

        if not ok:
            print("The frame could not be read.")
            break

        frame = cv2.flip(frame, 1)

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        result = detector.detect(mp_image)

        # Reset on every frame: if there is no gesture, it stays None
        detected_gesture = None

        if result.hand_landmarks:
            draw_hand(frame, result.hand_landmarks[0])
            landmarks = result.hand_landmarks[0]

            for gesture in gestures:
                if gesture.detect(landmarks):
                    # Store the gesture name and stop searching
                    detected_gesture = gesture.name
                    break

            # Angle of each servo according to how bent each finger is
            height, width = frame.shape[:2]
            angles = calculate_servo_angles(landmarks, width, height)

            y = 120
            for finger, measured in angles.items():
                servo = config["servos"][finger]
                angle = calibrate(measured, servo["straight"], servo["bent"],
                                  servo["min_angle"], servo["max_angle"])
                servos[finger].execute(angle)
                cv2.putText(frame, f"{finger}: {int(angle)}", (10, y),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                y += 30

        # ALWAYS called, even without a hand, so the history moves forward
        stable_gesture = stabilizer.update(detected_gesture)

        if stable_gesture is not None:
            cv2.putText(frame, f"Stable gesture: {stable_gesture}", (10, 80),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

        # Only True in the frame where the stable gesture changes
        is_new_gesture = stable_gesture != last_gesture
        last_gesture = stable_gesture

        if stable_gesture is not None:
            try:
                # Shortcut: a stable gesture applies the fixed pose in config
                pose = config["gestures"][stable_gesture]
                for finger, angle in pose.items():
                    servos[finger].execute(angle)

                # Logged once per gesture, not on every frame
                if is_new_gesture:
                    log_gesture(CSV_PATH, stable_gesture, pose)
            except KeyError as error:
                if is_new_gesture:
                    print("Missing in config.json:", error)
            except ValueError as error:
                if is_new_gesture:
                    print("Invalid angle in config.json:", error)

        cv2.imshow("GestureLab", frame)

        # The X of the pygame window also closes the program
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                should_quit = True

        # Without a hand in view, the servos keep their last angle
        hand_3d.draw(screen, servos)
        pygame.display.flip()

        if cv2.waitKey(1) == ord("q") or should_quit:
            break

    camera.release()
    hand_3d.close()
    pygame.quit()
    detector.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
