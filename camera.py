from picamzero import Camera
import os
import time

home_dir = os.environ['HOME'] #set the location of your home directory
cam = Camera()


def takePhoto():
    timestr = time.strftime("%Y_%m_%d-%H_%M_%S")
    path = f"{home_dir}/Desktop/picture_{timestr}.jpg"
    
    #cam.start_preview()
    cam.take_photo(path)
    #cam.stop_preview()
    
    return path


if __name__ == '__main__':
    takePhoto()