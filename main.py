from root.root import execute
# from tests.test import test_detect_sole


if __name__ == "__main__":
    execute()
    # test_detect_sole()
    # import cv2

    # # Hàm xử lý sự kiện chuột
    # def show_bgr(event, x, y, flags, param):
    #     if event == cv2.EVENT_LBUTTONDOWN:  # Click chuột trái
    #         hsv_img = cv2.cvtColor(param, cv2.COLOR_BGR2HSV)
    #         h, s, v = hsv_img[y, x]
    #         b, g, r = param[y, x]
    #         print(f"B: {b}, G: {g}, R: {r}, H: {h}, S: {s}, V: {v}")

    # # Đọc ảnh
    # img = cv2.imread("E:/2. GE/26. Adidas/code/check_sole_primer_demo/data/result/black/Detected_WIN_20250813_15_14_06_Pro.jpg", cv2.IMREAD_COLOR_BGR)

    # cv2.namedWindow("Image")
    # cv2.setMouseCallback("Image", show_bgr, img)

    # while True:
    #     cv2.imshow("Image", img)
    #     if cv2.waitKey(1) & 0xFF == 27:  # ESC để thoát
    #         break

    # cv2.destroyAllWindows()