
import math
from collections import deque


class DistanceEstimator:
    def __init__(self, reference_distance=50.0):
        self.reference_distance = reference_distance
        self.reference_pixels = None

        # Menstabilkan hasil pengukuran
        self.distance_history = deque(maxlen=10)

    def get_eye_pixel_distance(self, landmarks, image_width, image_height):
        # Titik sudut mata kiri dan kanan
        left_inner = landmarks.landmark[133]
        right_inner = landmarks.landmark[362]

        x1 = left_inner.x * image_width
        y1 = left_inner.y * image_height

        x2 = right_inner.x * image_width
        y2 = right_inner.y * image_height

        # Menghitung jarak Euclidean dalam piksel
        pixel_distance = math.sqrt(
            (x2 - x1) ** 2 + (y2 - y1) ** 2
        )

        return pixel_distance

    def calibrate(self, pixel_distance):
        if pixel_distance <= 0:
            return False

        self.reference_pixels = pixel_distance
        self.distance_history.clear()

        return True

    def estimate(self, pixel_distance):
        if self.reference_pixels is None:
            return None

        if pixel_distance <= 0:
            return None

        # Rumus estimasi jarak berdasarkan kalibrasi
        distance = (
            self.reference_distance *
            self.reference_pixels /
            pixel_distance
        )

        self.distance_history.append(distance)

        # Moving average
        average_distance = sum(self.distance_history) / len(
            self.distance_history
        )

        return average_distance
