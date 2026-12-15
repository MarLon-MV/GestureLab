import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(
    os.path.abspath(__file__)), "config.json")


def load_config(path):
    # utf-8 so the file is read the same way on every system
    with open(path, "r", encoding="utf-8") as file:
        # json.load turns the content into a dictionary
        config = json.load(file)
    return config


if __name__ == "__main__":
    config = load_config(CONFIG_PATH)
    print(config["servos"]["index"])
    print(config["gestures"]["fist"])
