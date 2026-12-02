
import cv2


class Camera:
    def __init__(self, camera_index=0):
        self.camera = cv2.VideoCapture(camera_index)

        if not self.camera.isOpened():
            raise RuntimeError("Kamera laptop tidak dapat dibuka.")

        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    def read(self):
        success, frame = self.camera.read()

        if not success:
            return None

        return cv2.flip(frame, 1)

    def release(self):
        if self.camera is not None:
            self.camera.release()
            cv2.destroyAllWindows()
