import math

WRIST = 0
PINCH_THRESHOLD = 0.3
# Dictionary: finger name -> tuple (tip, middle joint)
FINGERS = {
    "index": (8, 6),     # index tip, index PIP
    "middle": (12, 10),  # middle tip, middle PIP
    "ring": (16, 14),    # ring tip, ring PIP
    "pinky": (20, 18),   # pinky tip, pinky PIP
}


class Gesture:
    def __init__(self, name):
        self.name = name

    def detect(self, landmarks):
        # Every derived class must override this method
        raise NotImplementedError("Every gesture must implement detect()")

    def distance(self, point_a, point_b):
        return math.dist((point_a.x, point_a.y), (point_b.x, point_b.y))

    def is_finger_extended(self, landmarks, tip, joint):
        # Extended: the tip is farther from the wrist than the joint
        wrist_to_tip = self.distance(landmarks[WRIST], landmarks[tip])
        wrist_to_joint = self.distance(landmarks[WRIST], landmarks[joint])
        return wrist_to_tip > wrist_to_joint

    def is_thumb_extended(self, landmarks):
        # The thumb is measured from the base of the pinky (17), not the wrist.
        # Its tip is point 4 and its joint is point 3.
        base_to_tip = self.distance(landmarks[17], landmarks[4])  # pinky base, thumb tip
        base_to_joint = self.distance(landmarks[17], landmarks[3])  # pinky base, thumb IP
        return base_to_tip > base_to_joint

    def count_fingers(self, landmarks):
        total = 0

        if self.is_thumb_extended(landmarks):
            total += 1

        for tip, joint in FINGERS.values():
            if self.is_finger_extended(landmarks, tip, joint):
                total += 1

        return total


class OpenHandGesture(Gesture):
    def __init__(self):
        super().__init__("open_hand")

    def detect(self, landmarks):
        return self.count_fingers(landmarks) == 5


class FistGesture(Gesture):
    def __init__(self):
        super().__init__("fist")

    def detect(self, landmarks):
        # A fist is a closed hand, that is, no finger is extended.
        return self.count_fingers(landmarks) == 0


class PinchGesture(Gesture):
    def __init__(self):
        # Calls the base class constructor with the name "pinch"
        super().__init__("pinch")

    def calculate_ratio(self, landmarks):
        # Distance between the tips of the thumb and the index finger
        thumb_to_index = self.distance(landmarks[4], landmarks[8])  # thumb tip, index tip
        # Size of the palm (from the wrist to point 9)
        palm_size = self.distance(landmarks[WRIST], landmarks[9])  # wrist, middle base
        # The first one divided by the second one
        return thumb_to_index / palm_size

    def detect(self, landmarks):
        # 1. Thumb and index together: the ratio is below the threshold
        if self.calculate_ratio(landmarks) >= PINCH_THRESHOLD:
            return False

        # 2. Middle, ring and pinky must be extended (the index does not count)
        for name in ["middle", "ring", "pinky"]:
            tip, joint = FINGERS[name]
            if not self.is_finger_extended(landmarks, tip, joint):
                return False

        # 3. If no check failed, it is a pinch
        return True
