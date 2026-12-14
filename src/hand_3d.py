# 3D hand.
# The model (models/handbot/) is by Devashish Harsh, MIT license:
# https://github.com/DevashishHarsh/OpenCV-HandBot
# This code, which connects it to the servos, belongs to GestureLab.
import os

import numpy as np
import pybullet as p
import pygame

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_3D_PATH = os.path.join(PROJECT_DIR, "models", "handbot", "HandBot.urdf")

# finger -> numbers of its 3 joints in the model
JOINTS = {
    "pinky": (5, 6, 7),
    "ring": (8, 9, 10),
    "middle": (11, 12, 13),
    "index": (14, 15, 16),
    "thumb": (17, 18, 19),
}

WIDTH, HEIGHT = 600, 500
# Drawn smaller and then scaled up: it is quite a lot faster this way
WIDTH_3D, HEIGHT_3D = 420, 350
BACKGROUND = (30, 30, 30)


def draw_bars(screen, servos):
    font = pygame.font.Font(None, 22)
    y = 20
    for name, servo in servos.items():
        text = font.render(name, True, (200, 200, 200))
        screen.blit(text, (440, y))
        # Grey background bar and, on top, the part proportional to the angle
        length = int(70 * servo.angle / servo.max_angle)
        pygame.draw.rect(screen, (70, 70, 70), (510, y + 3, 70, 9))
        pygame.draw.rect(screen, (80, 200, 160), (510, y + 3, length, 9))
        y += 22


class Hand3D:
    def __init__(self):
        # DIRECT: PyBullet computes and draws in memory, without a window
        self.client = p.connect(p.DIRECT)
        self.model = p.loadURDF(MODEL_3D_PATH, useFixedBase=True)
        # Where the virtual camera looks from
        self.view = p.computeViewMatrixFromYawPitchRoll(
            cameraTargetPosition=(0.04, 0.01, 0.09), distance=0.46,
            yaw=20, pitch=-10, roll=0, upAxisIndex=2)
        self.lens = p.computeProjectionMatrixFOV(
            fov=40, aspect=WIDTH / HEIGHT, nearVal=0.01, farVal=5)

    def move(self, servos):
        for finger, joints in JOINTS.items():
            servo = servos[finger]
            ratio = servo.angle / servo.max_angle
            for number in joints:
                # Joint limits (in radians) according to the model.
                # Some bend in the positive direction, others in the negative
                data = p.getJointInfo(self.model, number)
                minimum, maximum = data[8], data[9]
                limit = maximum if maximum > 0 else minimum
                p.resetJointState(self.model, number, ratio * limit)

    def draw(self, screen, servos):
        self.move(servos)
        response = p.getCameraImage(
            WIDTH_3D, HEIGHT_3D, self.view, self.lens,
            lightDirection=(1, 1, 1), renderer=p.ER_TINY_RENDERER)
        # It comes as RGBA; pygame only needs RGB
        pixels = np.reshape(response[2], (HEIGHT_3D, WIDTH_3D, 4))
        pixels = pixels[:, :, :3].astype(np.uint8)
        # The "mask" is -1 where there is no model: paint the background there
        mask = np.reshape(response[4], (HEIGHT_3D, WIDTH_3D))
        pixels[mask < 0] = BACKGROUND
        # Flipped horizontally so it works as a mirror, like the camera
        pixels = np.ascontiguousarray(pixels[:, ::-1])
        surface = pygame.image.frombuffer(
            pixels.tobytes(), (WIDTH_3D, HEIGHT_3D), "RGB")
        screen.blit(
            pygame.transform.smoothscale(surface, (WIDTH, HEIGHT)), (0, 0))
        draw_bars(screen, servos)

    def close(self):
        p.disconnect(self.client)
