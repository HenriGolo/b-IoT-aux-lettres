from distanceSensor import *
from camera import *

import time
import threading


def take_photos():
    while True:
        time.sleep(300)
        takePhoto()


def check_distance():
    while True:
        time.sleep(0.5)
        dist = distance()
        print("Measured Distance = %.1f cm" % dist)
        
        if (dist < 50):
            takePhoto()


if __name__ == "__main__":
    photo_thread = threading.Thread(
        target=take_photos,
        name="camera",
        daemon=True,
    )
    sensor_thread = threading.Thread(
        target=check_distance,
        name="distance-sensor",
        daemon=True,
    )

    photo_thread.start()
    sensor_thread.start()

    photo_thread.join()
    sensor_thread.join()
    