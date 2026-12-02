
from config.settings import MIN_DISTANCE, MAX_DISTANCE
import winsound
import time


class DistanceWarning:

    def __init__(self):
        self.last_warning_time = 0
        self.warning_interval = 2

    def check(self, distance):

        if distance is None:
            return "TIDAK TERDETEKSI", (255, 255, 255)

        if distance < MIN_DISTANCE:
            return "TERLALU DEKAT", (0, 0, 255)

        elif distance <= MAX_DISTANCE:
            return "JARAK NORMAL", (0, 255, 0)

        else:
            return "TERLALU JAUH", (0, 255, 255)

    def speak_warning(self, status):

        current_time = time.time()

        if status == "TERLALU DEKAT":

            if current_time - self.last_warning_time >= self.warning_interval:

                # Alarm berbunyi dua kali
                winsound.Beep(1000, 250)
                time.sleep(0.15)
                winsound.Beep(1000, 250)

                self.last_warning_time = time.time()

    def close(self):
        pass
