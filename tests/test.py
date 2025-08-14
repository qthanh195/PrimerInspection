import cv2
from src.process.check_primer import detect_primer, detect_primer_bgr_black, detect_primer_hsv_black, detect_primer_hsv
from src.process.yolo import detect_sole
import os
def test_detect_sole():
    folder_path = "data/sole_black"
    folder_output = "data/result/black"
    # Đọc tất cả ảnh trong thư mục data
    image_files = [f for f in os.listdir(folder_path) if f.endswith(".jpg")]
    for image_file in image_files:
        image = cv2.imread(os.path.join(folder_path, image_file), cv2.IMREAD_COLOR_BGR)
        image_sole = detect_sole(image)
        name_detect = f"Detected_{image_file}"
        cv2.imwrite(os.path.join(folder_output, name_detect), image_sole)

        image_primer = detect_primer_hsv(image_sole)
        name_detect_primer = f"Primer_{image_file}"
        cv2.imwrite(os.path.join(folder_output, name_detect_primer), image_primer)

