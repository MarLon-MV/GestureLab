class Actuator:
    def __init__(self, name):
        self.name = name

    def execute(self, value):
        # Every derived class must override this method
        raise NotImplementedError("Every actuator must implement execute()")


class ServoActuator(Actuator):
    def __init__(self, name, min_angle=0, max_angle=180):
        super().__init__(name)
        # Own limits of each servo
        self.min_angle = min_angle
        self.max_angle = max_angle
        # Starts at the minimum position
        self.angle = min_angle

    def execute(self, value):
        # Rejects the angles the servo cannot reach
        if value < self.min_angle or value > self.max_angle:
            raise ValueError(
                f"Value {value} out of range [{self.min_angle}, {self.max_angle}]")
        # Only stored if the value is valid
        self.angle = value


def create_servos(config):
    servos = {}
    for name, data in config["servos"].items():
        # One servo for each finger in the config
        servos[name] = ServoActuator(
            name, data["min_angle"], data["max_angle"])
    return servos


if __name__ == "__main__":
    servo = ServoActuator("index")
    servo.execute(90)
    print(servo.angle)      # expected: 90
    try:
        servo.execute(200)
    except ValueError as error:
        print("Error:", error)
    print(servo.angle)      # expected: 90 (unchanged)
