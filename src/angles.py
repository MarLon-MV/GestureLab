import math

# finger -> (base, middle joint, tip), as MediaPipe landmark numbers
ANGLE_POINTS = {
    "thumb": (2, 3, 4),      # thumb MCP, thumb IP, thumb tip
    "index": (5, 6, 8),      # index MCP, index PIP, index tip
    "middle": (9, 10, 12),   # middle MCP, middle PIP, middle tip
    "ring": (13, 14, 16),    # ring MCP, ring PIP, ring tip
    "pinky": (17, 18, 20),   # pinky MCP, pinky PIP, pinky tip
}


def calculate_angle(a, b, c):
    # a, b, c are (x, y) tuples. Returns the angle at b, between 0 and 180
    # Direction of the segment b->a (atan2 takes y first)
    angle_a = math.atan2(a[1] - b[1], a[0] - b[0])
    # Direction of the segment b->c
    angle_c = math.atan2(c[1] - b[1], c[0] - b[0])
    # Difference between both directions, in degrees and without sign
    angle = math.degrees(angle_c - angle_a)
    angle = abs(angle)
    # Keep the smallest angle
    if angle > 180:
        angle = 360 - angle
    return angle


def calculate_servo_angles(landmarks, width, height):
    angles = {}
    for finger, (base, middle, tip) in ANGLE_POINTS.items():
        # Points in pixels (otherwise the image distorts the angles)
        a = (landmarks[base].x * width, landmarks[base].y * height)
        b = (landmarks[middle].x * width, landmarks[middle].y * height)
        c = (landmarks[tip].x * width, landmarks[tip].y * height)
        # Angle of the middle joint
        angle = calculate_angle(a, b, c)
        # Straight finger (180) = servo 0; the more it bends, the higher
        angles[finger] = 180 - angle
    return angles


def calibrate(measured, straight, bent, min_angle, max_angle):
    # How far along its travel the finger is: 0 = straight, 1 = fully bent
    ratio = (measured - straight) / (bent - straight)
    angle = min_angle + ratio * (max_angle - min_angle)
    # Clamp so it stays within the servo limits
    return max(min_angle, min(angle, max_angle))


if __name__ == "__main__":
    print(calculate_angle((0, 0), (1, 0), (2, 0)))  # straight: 180
    print(calculate_angle((0, 0), (1, 0), (1, 1)))  # bent: 90
