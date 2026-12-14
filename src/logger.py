import csv
import os
from datetime import datetime

# data/log.csv in the project root, wherever the program is run from
CSV_PATH = os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "data", "log.csv")


def log_gesture(path, gesture, pose):
    # Git does not keep empty folders: create it if it does not exist
    os.makedirs(os.path.dirname(path), exist_ok=True)
    # Must be checked before opening, because opening already creates the file
    file_exists = os.path.exists(path)
    # "a" appends at the end; newline="" avoids blank lines in the CSV
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        # The header is only written the first time
        if not file_exists:
            writer.writerow(["time", "gesture", "thumb",
                             "index", "middle", "ring", "pinky"])
        time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # *pose.values() spreads the 5 angles into 5 columns
        writer.writerow([time, gesture, *pose.values()])
