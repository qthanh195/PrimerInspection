from src.camera.handler_camera import CameraHandler
from src.process_image.check_primer import PrimerDetector
from src.process_image.yolo import DetectSole
import cv2

class backenhandler(CameraHandler, PrimerDetector, DetectSole):
    def __init__(self):
        super().__init__()
        self.image = None
        self.image_sole = None
        self.image_primer= None

    def capImageCamera(self, min_0, max_0, min_1, max_1, min_2, max_2, mode=""):
        # self.image = self.capture_image()
        self.image = cv2.imread("data\imgold\WIN_20250812_10_35_09_Pro.jpg", cv2.IMREAD_COLOR_BGR)    
        if self.image is None:
            print("No image captured from camera.")
            return None
        self.image_sole = self.detect_sole(self.image)
        
        if self.image_sole is None:
            print("No sole detected in the image.")
            return None
        print("Mode", mode)
        if mode == "BGR":
            self.image_primer = self.getImagePrimer_bgr(min_0, max_0, min_1, max_1, min_2, max_2)
            return self.image_primer
        elif mode == "HSV":
            self.image_primer = self.getImagePrimer_hsv(min_0, max_0, min_1, max_1, min_2, max_2)
            return self.image_primer
        print("No primer detected in the image.")
        return self.image_primer

    def getImagePrimer_bgr(self, bmin, bmax, gmin, gmax, rmin, rmax):
        
        return self.detect_primer_bgr(self.image_sole, bmin, bmax, gmin, gmax, rmin, rmax)

    def getImagePrimer_hsv(self, hmin, hmax, smin, smax, vmin, vmax):
        return self.detect_primer_hsv(self.image_sole, hmin, hmax, smin, smax, vmin, vmax)

    def handleLoadImage(self,image, min_0, max_0, min_1, max_1, min_2, max_2, mode=""):
        if image.shape[0] == 1080 or image.shape[1] == 1920:
            self.image_sole = self.detect_sole(image)
        else:
            self.image_sole = image
            
        if self.image_sole is None:
            print("No sole detected in the image.")
            return None
        print("Mode", mode)
        if mode == "BGR":
            self.image_primer = self.getImagePrimer_bgr(min_0, max_0, min_1, max_1, min_2, max_2)
            return self.image_primer
        elif mode == "HSV":
            self.image_primer = self.getImagePrimer_hsv(min_0, max_0, min_1, max_1, min_2, max_2)
            return self.image_primer
        print("No primer detected in the image.")
        return self.image_primer