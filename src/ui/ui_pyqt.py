import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

class ImageProcessingApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Processing Application")
        self.setGeometry(0, 0, 1920, 1080)
        
        # Image variables
        self.current_image = None
        self.original_image = None
        self.color_mode = "BGR"  # BGR or HSV
        
        # Camera
        self.camera = None
        
        # Initialize UI
        self.initUI()
        
        # Connect trackbar signals
        self.connect_signals()
        
    def initUI(self):
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel - Color controls
        left_panel = self.create_left_panel()
        main_layout.addWidget(left_panel, 1)
        
        # Center panel - Image display
        center_panel = self.create_center_panel()
        main_layout.addWidget(center_panel, 3)
        
        # Right panel - Information and controls
        right_panel = self.create_right_panel()
        main_layout.addWidget(right_panel, 1)
        
    def create_left_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Color mode selection
        mode_group = QGroupBox("Color Mode")
        mode_layout = QVBoxLayout(mode_group)
        
        self.bgr_radio = QRadioButton("BGR Mode")
        self.hsv_radio = QRadioButton("HSV Mode")
        self.bgr_radio.setChecked(True)
        
        mode_layout.addWidget(self.bgr_radio)
        mode_layout.addWidget(self.hsv_radio)
        
        layout.addWidget(mode_group)
        
        # BGR Controls
        self.bgr_group = QGroupBox("BGR Controls")
        bgr_layout = QVBoxLayout(self.bgr_group)
        
        # BGR Min values
        bgr_min_label = QLabel("BGR Min Values:")
        bgr_layout.addWidget(bgr_min_label)
        
        self.b_min_slider, self.b_min_value = self.create_slider_with_label("B Min:", 0, 255, 0)
        self.g_min_slider, self.g_min_value = self.create_slider_with_label("G Min:", 0, 255, 0)
        self.r_min_slider, self.r_min_value = self.create_slider_with_label("R Min:", 0, 255, 0)
        
        bgr_layout.addWidget(self.b_min_slider)
        bgr_layout.addWidget(self.b_min_value)
        bgr_layout.addWidget(self.g_min_slider)
        bgr_layout.addWidget(self.g_min_value)
        bgr_layout.addWidget(self.r_min_slider)
        bgr_layout.addWidget(self.r_min_value)
        
        # BGR Max values
        bgr_max_label = QLabel("BGR Max Values:")
        bgr_layout.addWidget(bgr_max_label)
        
        self.b_max_slider, self.b_max_value = self.create_slider_with_label("B Max:", 0, 255, 255)
        self.g_max_slider, self.g_max_value = self.create_slider_with_label("G Max:", 0, 255, 255)
        self.r_max_slider, self.r_max_value = self.create_slider_with_label("R Max:", 0, 255, 255)
        
        bgr_layout.addWidget(self.b_max_slider)
        bgr_layout.addWidget(self.b_max_value)
        bgr_layout.addWidget(self.g_max_slider)
        bgr_layout.addWidget(self.g_max_value)
        bgr_layout.addWidget(self.r_max_slider)
        bgr_layout.addWidget(self.r_max_value)
        
        layout.addWidget(self.bgr_group)
        
        # HSV Controls
        self.hsv_group = QGroupBox("HSV Controls")
        hsv_layout = QVBoxLayout(self.hsv_group)
        
        # HSV Min values
        hsv_min_label = QLabel("HSV Min Values:")
        hsv_layout.addWidget(hsv_min_label)
        
        self.h_min_slider, self.h_min_value = self.create_slider_with_label("H Min:", 0, 179, 0)
        self.s_min_slider, self.s_min_value = self.create_slider_with_label("S Min:", 0, 255, 0)
        self.v_min_slider, self.v_min_value = self.create_slider_with_label("V Min:", 0, 255, 0)
        
        hsv_layout.addWidget(self.h_min_slider)
        hsv_layout.addWidget(self.h_min_value)
        hsv_layout.addWidget(self.s_min_slider)
        hsv_layout.addWidget(self.s_min_value)
        hsv_layout.addWidget(self.v_min_slider)
        hsv_layout.addWidget(self.v_min_value)
        
        # HSV Max values
        hsv_max_label = QLabel("HSV Max Values:")
        hsv_layout.addWidget(hsv_max_label)
        
        self.h_max_slider, self.h_max_value = self.create_slider_with_label("H Max:", 0, 179, 179)
        self.s_max_slider, self.s_max_value = self.create_slider_with_label("S Max:", 0, 255, 255)
        self.v_max_slider, self.v_max_value = self.create_slider_with_label("V Max:", 0, 255, 255)
        
        hsv_layout.addWidget(self.h_max_slider)
        hsv_layout.addWidget(self.h_max_value)
        hsv_layout.addWidget(self.s_max_slider)
        hsv_layout.addWidget(self.s_max_value)
        hsv_layout.addWidget(self.v_max_slider)
        hsv_layout.addWidget(self.v_max_value)
        
        layout.addWidget(self.hsv_group)
        
        # Initially hide HSV controls
        self.hsv_group.hide()
        
        layout.addStretch()
        return panel
        
    def create_center_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Image display area
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("border: 2px solid gray; background-color: #f0f0f0;")
        self.image_label.setMinimumSize(800, 600)
        self.image_label.setText("No Image Loaded\nClick 'Capture from Camera' or load an image")
        
        layout.addWidget(self.image_label)
        
        # Image controls
        image_controls = QHBoxLayout()
        
        load_btn = QPushButton("Load Image")
        load_btn.clicked.connect(self.load_image)
        image_controls.addWidget(load_btn)
        
        save_btn = QPushButton("Save Image")
        save_btn.clicked.connect(self.save_image)
        image_controls.addWidget(save_btn)
        
        reset_btn = QPushButton("Reset")
        reset_btn.clicked.connect(self.reset_image)
        image_controls.addWidget(reset_btn)
        
        layout.addLayout(image_controls)
        
        return panel
        
    def create_right_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # Camera controls
        camera_group = QGroupBox("Camera Controls")
        camera_layout = QVBoxLayout(camera_group)
        
        self.capture_btn = QPushButton("Capture from Camera")
        self.capture_btn.clicked.connect(self.capture_from_camera)
        camera_layout.addWidget(self.capture_btn)
        
        self.preview_btn = QPushButton("Start Camera Preview")
        self.preview_btn.clicked.connect(self.toggle_camera_preview)
        camera_layout.addWidget(self.preview_btn)
        
        layout.addWidget(camera_group)
        
        # Threshold controls
        threshold_group = QGroupBox("Threshold Controls")
        threshold_layout = QVBoxLayout(threshold_group)
        
        self.threshold_slider, self.threshold_value = self.create_slider_with_label("Threshold:", 0, 255, 127)
        threshold_layout.addWidget(self.threshold_slider)
        threshold_layout.addWidget(self.threshold_value)
        
        apply_threshold_btn = QPushButton("Apply Threshold")
        apply_threshold_btn.clicked.connect(self.apply_threshold)
        threshold_layout.addWidget(apply_threshold_btn)
        
        layout.addWidget(threshold_group)
        
        # Information panel
        info_group = QGroupBox("Image Information")
        info_layout = QVBoxLayout(info_group)
        
        self.total_area_label = QLabel("Total Area: 0 pixels")
        self.filtered_area_label = QLabel("Filtered Area: 0 pixels")
        self.percentage_label = QLabel("Percentage: 0.00%")
        self.threshold_info_label = QLabel("Current Threshold: 127")
        
        info_layout.addWidget(self.total_area_label)
        info_layout.addWidget(self.filtered_area_label)
        info_layout.addWidget(self.percentage_label)
        info_layout.addWidget(self.threshold_info_label)
        
        layout.addWidget(info_group)
        
        layout.addStretch()
        return panel
        
    def create_slider_with_label(self, name, min_val, max_val, initial_val):
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(min_val)
        slider.setMaximum(max_val)
        slider.setValue(initial_val)
        
        label = QLabel(f"{name} {initial_val}")
        
        return slider, label
        
    def connect_signals(self):
        # Color mode signals
        self.bgr_radio.toggled.connect(self.color_mode_changed)
        self.hsv_radio.toggled.connect(self.color_mode_changed)
        
        # BGR slider signals
        self.b_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.b_min_value, "B Min:", v))
        self.g_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.g_min_value, "G Min:", v))
        self.r_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.r_min_value, "R Min:", v))
        self.b_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.b_max_value, "B Max:", v))
        self.g_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.g_max_value, "G Max:", v))
        self.r_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.r_max_value, "R Max:", v))
        
        # HSV slider signals
        self.h_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.h_min_value, "H Min:", v))
        self.s_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.s_min_value, "S Min:", v))
        self.v_min_slider.valueChanged.connect(lambda v: self.update_slider_label(self.v_min_value, "V Min:", v))
        self.h_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.h_max_value, "H Max:", v))
        self.s_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.s_max_value, "S Max:", v))
        self.v_max_slider.valueChanged.connect(lambda v: self.update_slider_label(self.v_max_value, "V Max:", v))
        
        # Threshold slider signal
        self.threshold_slider.valueChanged.connect(lambda v: self.update_slider_label(self.threshold_value, "Threshold:", v))
        self.threshold_slider.valueChanged.connect(self.update_threshold_info)
        
        # Color filter signals
        for slider in [self.b_min_slider, self.g_min_slider, self.r_min_slider,
                      self.b_max_slider, self.g_max_slider, self.r_max_slider,
                      self.h_min_slider, self.s_min_slider, self.v_min_slider,
                      self.h_max_slider, self.s_max_slider, self.v_max_slider]:
            slider.valueChanged.connect(self.apply_color_filter)
            
    def update_slider_label(self, label, name, value):
        label.setText(f"{name} {value}")
        
    def update_threshold_info(self, value):
        self.threshold_info_label.setText(f"Current Threshold: {value}")
        
    def color_mode_changed(self):
        if self.bgr_radio.isChecked():
            self.color_mode = "BGR"
            self.bgr_group.show()
            self.hsv_group.hide()
        else:
            self.color_mode = "HSV"
            self.bgr_group.hide()
            self.hsv_group.show()
        self.apply_color_filter()
        
    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Load Image", "", "Image files (*.jpg *.jpeg *.png *.bmp)")
        if file_path:
            self.original_image = cv2.imread(file_path)
            self.current_image = self.original_image.copy()
            self.display_image(self.current_image)
            self.update_image_info()
            
    def save_image(self):
        if self.current_image is not None:
            file_path, _ = QFileDialog.getSaveFileName(self, "Save Image", "", "Image files (*.jpg *.jpeg *.png *.bmp)")
            if file_path:
                cv2.imwrite(file_path, self.current_image)
                
    def reset_image(self):
        if self.original_image is not None:
            self.current_image = self.original_image.copy()
            self.display_image(self.current_image)
            self.update_image_info()
            
    def capture_from_camera(self):
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
            
        ret, frame = self.camera.read()
        if ret:
            self.original_image = frame.copy()
            self.current_image = frame.copy()
            self.display_image(self.current_image)
            self.update_image_info()
            
    def toggle_camera_preview(self):
        # This is a simplified version - in a full implementation you'd want a timer for continuous preview
        if self.preview_btn.text() == "Start Camera Preview":
            self.preview_btn.setText("Stop Camera Preview")
            self.capture_from_camera()
        else:
            self.preview_btn.setText("Start Camera Preview")
            if self.camera:
                self.camera.release()
                self.camera = None
                
    def apply_color_filter(self):
        if self.original_image is None:
            return
            
        if self.color_mode == "BGR":
            # BGR filtering
            b_min = self.b_min_slider.value()
            g_min = self.g_min_slider.value()
            r_min = self.r_min_slider.value()
            b_max = self.b_max_slider.value()
            g_max = self.g_max_slider.value()
            r_max = self.r_max_slider.value()
            
            lower_bound = np.array([b_min, g_min, r_min])
            upper_bound = np.array([b_max, g_max, r_max])
            
            mask = cv2.inRange(self.original_image, lower_bound, upper_bound)
            self.current_image = cv2.bitwise_and(self.original_image, self.original_image, mask=mask)
            
        else:  # HSV mode
            # HSV filtering
            hsv_image = cv2.cvtColor(self.original_image, cv2.COLOR_BGR2HSV)
            
            h_min = self.h_min_slider.value()
            s_min = self.s_min_slider.value()
            v_min = self.v_min_slider.value()
            h_max = self.h_max_slider.value()
            s_max = self.s_max_slider.value()
            v_max = self.v_max_slider.value()
            
            lower_bound = np.array([h_min, s_min, v_min])
            upper_bound = np.array([h_max, s_max, v_max])
            
            mask = cv2.inRange(hsv_image, lower_bound, upper_bound)
            self.current_image = cv2.bitwise_and(self.original_image, self.original_image, mask=mask)
            
        self.display_image(self.current_image)
        self.update_image_info()
        
    def apply_threshold(self):
        if self.current_image is None:
            return
            
        gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
        threshold_value = self.threshold_slider.value()
        _, thresholded = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)
        self.current_image = cv2.cvtColor(thresholded, cv2.COLOR_GRAY2BGR)
        
        self.display_image(self.current_image)
        self.update_image_info()
        
    def display_image(self, image):
        if image is None:
            return
            
        height, width, channel = image.shape
        bytes_per_line = 3 * width
        
        # Scale image to fit label while maintaining aspect ratio
        label_size = self.image_label.size()
        pixmap = QPixmap.fromImage(QImage(image.data, width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped())
        scaled_pixmap = pixmap.scaled(label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        
        self.image_label.setPixmap(scaled_pixmap)
        
    def update_image_info(self):
        if self.current_image is None:
            return
            
        # Calculate areas
        gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
        total_area = gray.shape[0] * gray.shape[1]
        
        # Count non-zero pixels as filtered area
        filtered_area = np.count_nonzero(gray)
        percentage = (filtered_area / total_area) * 100 if total_area > 0 else 0
        
        self.total_area_label.setText(f"Total Area: {total_area:,} pixels")
        self.filtered_area_label.setText(f"Filtered Area: {filtered_area:,} pixels")
        self.percentage_label.setText(f"Percentage: {percentage:.2f}%")
        
    def closeEvent(self, event):
        if self.camera:
            self.camera.release()
        event.accept()

def main():
    app = QApplication(sys.argv)
    window = ImageProcessingApp()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()