import os
import time
from pathlib import Path

from picamzero import Camera


class CameraSensor(Camera):
    HOME_DIR = Path(os.environ['HOME'])

    def __init__(self, save_dir: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.working_dir = self.HOME_DIR / save_dir

    @staticmethod
    def get_from_list(items: list, index: int, default=None):
        """
        Returns the item at the given index in the items list or "default" if index is invalid
        Args:
            items (list): the list to use
            index (int): the index to check for the value
            default (any, optional): the value to return if the index is invalid. Defaults to None.

        Returns:
            any: the element at the given index in the list of default if index is invalid 
        """
        try:
            return items[index]
        except IndexError:
            return default

    def take_photo(self, *args, **kwargs) -> str:
        """
        Takes a photo, assigning metadata to the image if provided and returning its saving path 
        Returns:
            str: the path of the photo
        """
        filename = self.get_from_list(args, 0) or kwargs.get(
            'filename',
            time.strftime("%Y_%m_%d-%H_%M_%S"),
        )
        filename = f'{filename}.jpg'
        kwargs['filename'] = (self.working_dir / filename).name
        kwargs['gps_coordinates'] = self.get_from_list(args, 1) or kwargs.get(
            'gps_coordinates',
            None,
        )
        kwargs['latlon_coordinates'] = self.get_from_list(args, 2) or kwargs.get(
            'latlon_coordinates',
            None,
        )
        super().take_photo(**kwargs)
        return self.working_dir / filename


if __name__ == '__main__':
    CameraSensor().take_photo()
