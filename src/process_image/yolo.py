from ultralytics import YOLO
import numpy as np
import cv2

model_detect_sole = YOLO("./models/segment_sole.pt")
class DetectSole:
    def detect_sole(self, image):
        image_original = image.copy()
        image_sole = None
        results = model_detect_sole(image, conf = 0.9, retina_masks=True)
        if not results or results[0].masks is None or len(results[0].masks.xy) == 0:
            return image_sole
        
        for idx, result in enumerate(results):
                for i, seg in enumerate(result.masks.xy):
                    polygon = np.array(seg, dtype=np.int32)

                    # 1. Hình chữ nhật xoay bao quanh polygon
                    rect = cv2.minAreaRect(polygon)
                    box = cv2.boxPoints(rect)
                    box = np.int8(box)

                    # 2. Ma trận xoay
                    center, size, angle = rect
                    size = tuple([int(s) for s in size])
                    M = cv2.getRotationMatrix2D(center, angle, 1.0)

                    # 3. Xoay ảnh gốc
                    rotated = cv2.warpAffine(image_original, M, (image_original.shape[1], image_original.shape[0]))

                    # 4. Xoay polygon theo cùng ma trận
                    polygon_rotated = cv2.transform(np.array([polygon]), M)[0]

                    # 5. Tạo mask và vẽ polygon vào mask
                    mask = np.zeros(rotated.shape[:2], dtype=np.uint8)
                    cv2.fillPoly(mask, [polygon_rotated.astype(np.int32)], 255)

                    # 6. Áp mask lên ảnh xoay
                    masked_rotated = cv2.bitwise_and(rotated, rotated, mask=mask)

                    # 7. Cắt vùng theo bounding box sau khi xoay
                    x, y = int(center[0] - size[0] / 2), int(center[1] - size[1] / 2)
                    w, h = size
                    image_sole = masked_rotated[y:y+h, x:x+w]
        return image_sole