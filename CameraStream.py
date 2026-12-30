import cv2
import threading

class CameraStream:
    def __init__(self):
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.ret,self.frame = self.cap.read()
        self.stop = False
        threading.Thread(target=self.update,daemon=True).start()

    def update(self):
        while self.stop == False:
            self.ret,self.frame = self.cap.read()

    def read(self):
        return self.frame

    def release(self):
        self.stop = True
        self.cap.release()

    def resume(self):
        self.stop = False
        self.cap = cv2.VideoCapture(0)