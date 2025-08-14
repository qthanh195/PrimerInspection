import cv2
import time
import datetime

save_folder = "data\image_capture"

class CameraHandler:
    def __init__(self, cam_index=0):
        self.cam_index = cam_index

    def capture_image(self):
        print("Opening camera...")
        start_time = time.time()

        camera = cv2.VideoCapture(self.cam_index, cv2.CAP_DSHOW)
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

        if not camera.isOpened():
            camera.release()
            raise RuntimeError(f"Không thể mở camera index {self.cam_index}")

        print(f"Camera opened in {time.time() - start_time:.2f} seconds")

        ret, frame = camera.read()
        camera.release()

        if not ret or frame is None:
            raise RuntimeError("Không đọc được frame từ camera.")

        name_image = f"captured_image_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        cv2.imwrite(f"{save_folder}/{name_image}", frame)  # Lưu ảnh đã chụp để kiểm tra
        print("Image captured successfully.")
        return frame
