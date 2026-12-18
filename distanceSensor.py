import time

import RPi.GPIO as GPIO


class UltrasonicDistanceSensor:
    GPIO_TRIGGER = 23
    GPIO_ECHO = 24
    SOUND_SPEED = 34300  # cm/s, dans l'air

    def __init__(self, trigger_pin: int = GPIO_TRIGGER, echo_pin: int = GPIO_ECHO):
        # set GPIO Pins
        self.trigger = trigger_pin
        self.echo = echo_pin
        self._setup_done = False

    def setup(self, force: bool = False) -> None:
        """
        Sets the sensor up, assigning the correct pins to the correct functions
        Args:
            force (bool, optional): should the setup be forced even if already completed before. Defaults to False.
        """
        if not self._setup_done or force:
            # GPIO Mode (BOARD / BCM)
            GPIO.setmode(GPIO.BCM)
            # set GPIO direction (IN / OUT)
            GPIO.setup(self.trigger, GPIO.OUT)
            GPIO.setup(self.echo, GPIO.IN)
            self._setup_done = True

    def get_distance(self) -> int:
        """
        Computed and returns the sensed distance (in cm)
        Returns:
            int: the sensed distanced in cm
        """
        self.setup()

        # set Trigger to HIGH
        GPIO.output(GPIO_TRIGGER, True)

        # set Trigger after 0.01ms to LOW
        time.sleep(0.00001)
        GPIO.output(GPIO_TRIGGER, False)

        startTime = 0
        stopTime = 0

        # save StartTime
        while GPIO.input(GPIO_ECHO) == 0:
            startTime = time.time()

        # save time of arrival
        while GPIO.input(GPIO_ECHO) == 1:
            stopTime = time.time()

        # time difference between start and arrival
        timeElapsed = stopTime - startTime
        # multiply with the sonic speed and divide by 2, because there and back
        return (timeElapsed * self.SOUND_SPEED) / 2


if __name__ == '__main__':
    try:
        sensor = UltrasonicDistanceSensor()
        while True:
            dist = sensor.get_distance()
            print("Measured Distance = %.1f cm" % dist)
            time.sleep(0.5)

        # Reset by pressing CTRL + C
    except KeyboardInterrupt:
        print("Measurement stopped by User")
        GPIO.cleanup()
