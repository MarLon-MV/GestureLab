import matplotlib.pyplot as plt
import pandas as pd

from logger import CSV_PATH


def main(path=CSV_PATH):
    # The CSV does not exist until main.py logs the first gesture
    try:
        data = pd.read_csv(path, encoding="utf-8")
    except FileNotFoundError:
        print("There is no log yet. Run this first: python src/main.py")
        return

    # Counts how many times each gesture appears in the "gesture" column
    counts = data["gesture"].value_counts()

    counts.plot(kind="bar")
    plt.title("Times each gesture was used")
    plt.xlabel("Gesture")
    plt.ylabel("Times")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
