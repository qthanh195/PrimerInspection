import cv2
import numpy as np

class PrimerDetector:
    def __init__(self):
        self.primer_pixels = 0

    def detect_primer_hsv(self, image, hmin, hmax, smin, smax, vmin, vmax):
        image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(image_hsv)
        mask = (h > hmin) & (h < hmax) & (s > smin) & (s < smax) & (v > vmin) & (v < vmax)
        image_primer = image.copy()
        image_primer[mask] = (0, 255, 0)
        self.primer_pixels = np.count_nonzero(mask)
        return image_primer

    def detect_primer_bgr(self, image, bmin, bmax, gmin, gmax, rmin, rmax):
        mask_nonzero = np.any(image > 0, axis=2)
        # Tạo mask theo min-max
        mask_range = (
            (image[:, :, 0] >= bmin) & (image[:, :, 0] <= bmax) &
            (image[:, :, 1] >= gmin) & (image[:, :, 1] <= gmax) &
            (image[:, :, 2] >= rmin) & (image[:, :, 2] <= rmax)
        )
        # Chỉ áp dụng mask trên vùng nonzero
        mask = mask_nonzero & mask_range
        image_primer = image.copy()
        image_primer[mask] = (0, 255, 0)
        self.primer_pixels = np.count_nonzero(mask)
        return image_primer


    # def detect_primer_hsv(image, hmax, hmin, smax, smin, vmax, vmin):
    #     image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    #     h, s, v = cv2.split(image_hsv)
    #     mask_h = (120 >= h) & (h >= 105)
    #     mask_v = (v > 55)
    #     mask_s = (s > 120)
    #     mask = mask_h & mask_v & mask_s
    #     print(mask)
    #     image[mask] = (0, 255, 0)
    #     return image

# def detect_primer_bgr_black(image):
#     b, g, r = cv2.split(image)
#     mask_b = (b > 90)
#     mask_r = (r < 100)
#     mask = mask_b  & mask_r
#     image[mask] = (0, 255, 0)
#     return image

# def detect_primer_hsv_black(image):
#     image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
#     h, s, v = cv2.split(image_hsv)
#     print(f"HSV: H={h.mean()}, S={s.mean()}, V={v.mean()}")
#     mask_h = (h > 200)
#     mask_s = (v > 35)
#     mask = mask_h & mask_s
#     image[mask] = (0, 255, 0)
#     return image



# import cv2

#     # Hàm xử lý sự kiện chuột
#     def show_bgr(event, x, y, flags, param):
#         if event == cv2.EVENT_LBUTTONDOWN:  # Click chuột trái
#             hsv_img = cv2.cvtColor(param, cv2.COLOR_BGR2HSV)
#             h, s, v = hsv_img[y, x]
#             b, g, r = param[y, x]
#             print(f"B: {b}, G: {g}, R: {r}, H: {h}, S: {s}, V: {v}")

#     # Đọc ảnh
#     img = cv2.imread("Detected_Sole.jpg", cv2.IMREAD_COLOR_BGR)

#     cv2.namedWindow("Image")
#     cv2.setMouseCallback("Image", show_bgr, img)

#     while True:
#         cv2.imshow("Image", img)
#         if cv2.waitKey(1) & 0xFF == 27:  # ESC để thoát
#             break

#     cv2.destroyAllWindows()

def detect_primer_bgr_max_min(image, b_max, b_min, g_max, g_min, r_max, r_min):
    b, g, r = cv2.split(image)
    mask_b = (b > b_min) & (b < b_max)
    mask_g = (g > g_min) & (g < g_max)
    mask_r = (r > r_min) & (r < r_max)
    mask = mask_b & mask_g & mask_r
    image[mask] = (0, 255, 0)
    return image

def detect_primer_hsv_max_min(image, h_max, h_min, s_max, s_min, v_max, v_min):
    image_hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(image_hsv)
    mask_h = (h_min <= h) & (h <= h_max)
    mask_v = (v_min <= v) & (v <= v_max)
    mask_s = (s_min <= s) & (s <= s_max)
    mask = mask_h & mask_v & mask_s
    image[mask] = (0, 255, 0)
    return image

def tool_bgr_hsv():
    import cv2
    import numpy as np

    # --- Cấu hình ---
    image_path = "E:\\2. GE\\26. Adidas\\code\\check_sole_primer_demo\\data\\result\\black\\Detected_WIN_20250813_15_14_06_Pro.jpg"  # đường dẫn ảnh gốc
    save_path = "output.jpg"  # nơi lưu ảnh sau chỉnh

    # Đọc ảnh
    img = cv2.imread(image_path)
    if img is None:
        raise FileNotFoundError(f"Không tìm thấy ảnh: {image_path}")

    # Tạo cửa sổ
    cv2.namedWindow("Adjust", cv2.WINDOW_NORMAL)

    # Mode: 0 = HSV, 1 = RGB
    mode = 0  

    def nothing(x):
        pass

    # Tạo thanh trượt HSV
    cv2.createTrackbar("Hue min", "Adjust", 0, 179, nothing)
    cv2.createTrackbar("Hue max", "Adjust", 179, 179, nothing)
    cv2.createTrackbar("Sat", "Adjust", 0, 255, nothing)
    cv2.createTrackbar("Val", "Adjust", 0, 255, nothing)

    # Tạo thanh trượt RGB
    cv2.createTrackbar("R", "Adjust", 0, 255, nothing)
    cv2.createTrackbar("G", "Adjust", 0, 255, nothing)
    cv2.createTrackbar("B", "Adjust", 0, 255, nothing)

    # Thanh trượt chọn chế độ
    cv2.createTrackbar("Mode (0=HSV, 1=RGB)", "Adjust", 0, 1, nothing)

    while True:
        display_img = img.copy()
        mode = cv2.getTrackbarPos("Mode (0=HSV, 1=RGB)", "Adjust")

        if mode == 0:
            # Lấy giá trị thanh trượt HSV
            h = cv2.getTrackbarPos("Hue", "Adjust")
            s = cv2.getTrackbarPos("Sat", "Adjust")
            v = cv2.getTrackbarPos("Val", "Adjust")

            # Chuyển ảnh sang HSV
            hsv = cv2.cvtColor(display_img, cv2.COLOR_BGR2HSV)
            h_channel, s_channel, v_channel = cv2.split(hsv)

            # Cộng/trừ giá trị
            h_channel = cv2.add(h_channel, h)
            s_channel = cv2.add(s_channel, s)
            v_channel = cv2.add(v_channel, v)

            hsv = cv2.merge([h_channel, s_channel, v_channel])
            display_img = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

        else:
            # Lấy giá trị thanh trượt RGB
            r = cv2.getTrackbarPos("R", "Adjust")
            g = cv2.getTrackbarPos("G", "Adjust")
            b = cv2.getTrackbarPos("B", "Adjust")

            b_channel, g_channel, r_channel = cv2.split(display_img)
            b_channel = cv2.add(b_channel, b)
            g_channel = cv2.add(g_channel, g)
            r_channel = cv2.add(r_channel, r)

            display_img = cv2.merge([b_channel, g_channel, r_channel])

        # Hiển thị ảnh
        cv2.imshow("Adjust", display_img)

        key = cv2.waitKey(1) & 0xFF
        if key == 27:  # ESC thoát
            break
        elif key == ord("s"):  # Lưu ảnh
            cv2.imwrite(save_path, display_img)
            print(f"Đã lưu ảnh: {save_path}")

    cv2.destroyAllWindows()