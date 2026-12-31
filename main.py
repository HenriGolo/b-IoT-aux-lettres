import os
import threading

from PIL import Image

from camera import CameraSensor
from distanceSensor import UltrasonicDistanceSensor
from prediction import analyseImage

class BIoT:
    def __init__(
        self,
        distance_timer: float | int = 0.5,
        camera_timer: float | int = 300,
        distance_threshold: float = 50,
    ):
        # Capteur de distance
        self.distance_sensor = UltrasonicDistanceSensor()
        self.distance_timer = distance_timer
        self.distance_threshold = distance_threshold

        # Camera
        self.camera_sensor = CameraSensor()
        self.camera_timer = camera_timer

    def start(self):
        """
        Starts the program, creating a thread to check the distance regularly for incoming deliveries 
        and one to take a photo regularly for missed deliveries
        """
        distance_thread = threading.Thread(
            target=self.get_distance,
            name='distance',
            daemon=True,
        )
        camera_thread = threading.Thread(
            target=self.take_photo,
            name='camera',
            daemon=True,
        )
        # Start the threads
        distance_thread.start()
        camera_thread.start()
        # Wait for their completion
        distance_thread.join()
        camera_thread.join()

    def get_distance(self) -> int:
        """
        Computes and returns the sensed distance
        Returns:
            int: the sensed distance
        """
        time.sleep(self.distance_timer)
        distance = (self.distance_sensor.get_distance())
        print(distance)
        return distance

    def take_photo(self) -> os.PathLike:
        """
        Takes a photo and returns its saving location
        Returns:
            os.PathLike: the path of the saved photo
        """
        time.sleep(self.camera_timer)
        path = self.camera_sensor.take_photo()
        print(f'Image sauvegardée {path}')
        return path
    
    def analyse_photo(self, imagePath : os.PathLike) -> list[str]:
        """
        Analyses a photo and predicts the object on it
        Args:
            imagePath (os.PathLike): Image path

        Returns:
            list[str]: Classes detected
        """
        return analyseImage(imagePath)

    def combine(self):
        """
        Takes and display a photo if the sensed distance is below the threshold
        """
        if self.get_distance() <= self.distance_threshold:
            image = Image.open(path := self.take_photo())
            image.show()


if __name__ == "__main__":
    biot = BIoT()
    biot.start()
