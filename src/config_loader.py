import json
import os

# Folder that contains this file (src)
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
# The folder above is the project root
PROJECT_DIR = os.path.dirname(SRC_DIR)
# Full path of config.json, wherever the program is run from
CONFIG_PATH = os.path.join(PROJECT_DIR, "config.json")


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
