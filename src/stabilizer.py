from collections import deque

STABLE_FRAMES = 5


class Stabilizer:
    def __init__(self):
        # Creates self.history as a deque with maxlen=STABLE_FRAMES
        self.history = deque(maxlen=STABLE_FRAMES)

    def update(self, gesture_name):
        # Adds gesture_name to the history (append method)
        self.history.append(gesture_name)
        # If the history is not full yet, return None
        if len(self.history) < STABLE_FRAMES:
            return None
        # If all the elements are equal, return that gesture
        if len(set(self.history)) == 1:
            return self.history[0]
        # Otherwise, return None
        return None
