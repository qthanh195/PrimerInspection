import sys
import cv2
import numpy as np
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from src.handler.handle import backenhandler

class RangeSlider(QWidget):
    rangeChanged = pyqtSignal(int, int)  # min_val, max_val
    
    def __init__(self, label, min_val=0, max_val=255, initial_min=0, initial_max=255):
        super().__init__()
        self.min_range = min_val
        self.max_range = max_val
        self.low_value = initial_min
        self.high_value = initial_max
        
        # Track states
        self.dragging_low = False
        self.dragging_high = False
        self.mouse_pos = 0
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 10, 0, 10)
        
        # Label and values
        header_layout = QHBoxLayout()
        self.label = QLabel(label)
        self.label.setStyleSheet("color: #B0B8C1; font-size: 12px; font-weight: 500;")
        
        self.value_label = QLabel(f"{initial_min} - {initial_max}")
        self.value_label.setStyleSheet("color: #FFFFFF; font-size: 12px; font-weight: 600;")
        
        header_layout.addWidget(self.label)
        header_layout.addStretch()
        header_layout.addWidget(self.value_label)
        
        layout.addLayout(header_layout)
        
        # Custom range slider widget
        self.range_widget = RangeSliderWidget(min_val, max_val, initial_min, initial_max)
        self.range_widget.rangeChanged.connect(self.on_range_changed)
        layout.addWidget(self.range_widget)
        
    def on_range_changed(self, min_val, max_val):
        self.low_value = min_val
        self.high_value = max_val
        self.value_label.setText(f"{min_val} - {max_val}")
        self.rangeChanged.emit(min_val, max_val)
    
    def get_values(self):
        return self.low_value, self.high_value

class RangeSliderWidget(QWidget):
    rangeChanged = pyqtSignal(int, int)
    
    def __init__(self, min_val=0, max_val=255, initial_min=0, initial_max=255):
        super().__init__()
        self.setMinimumHeight(40)
        self.setMaximumHeight(40)
        
        self.min_range = min_val
        self.max_range = max_val
        self.low_value = initial_min
        self.high_value = initial_max
        
        # Handle properties
        self.handle_radius = 9
        self.groove_height = 6
        self.dragging_low = False
        self.dragging_high = False
        
        self.setMouseTracking(True)
        
    def value_to_pixel(self, value):
        """Convert value to pixel position"""
        handle_margin = self.handle_radius
        slider_width = self.width() - 2 * handle_margin
        ratio = (value - self.min_range) / (self.max_range - self.min_range)
        return int(handle_margin + ratio * slider_width)
    
    def pixel_to_value(self, pixel):
        """Convert pixel position to value"""
        handle_margin = self.handle_radius
        slider_width = self.width() - 2 * handle_margin
        ratio = (pixel - handle_margin) / slider_width
        ratio = max(0, min(1, ratio))  # Clamp to [0, 1]
        return int(self.min_range + ratio * (self.max_range - self.min_range))
    
    def get_handle_rect(self, value):
        """Get handle rectangle for given value"""
        x = self.value_to_pixel(value) - self.handle_radius
        y = (self.height() - self.handle_radius * 2) // 2
        return QRect(x, y, self.handle_radius * 2, self.handle_radius * 2)
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw groove
        groove_y = (self.height() - self.groove_height) // 2
        groove_rect = QRect(self.handle_radius, groove_y, 
                           self.width() - 2 * self.handle_radius, self.groove_height)
        
        # Background groove
        painter.setBrush(QBrush(QColor("#2A2F3A")))
        painter.setPen(Qt.NoPen)
        painter.drawRoundedRect(groove_rect, self.groove_height // 2, self.groove_height // 2)
        
        # Active range
        low_x = self.value_to_pixel(self.low_value)
        high_x = self.value_to_pixel(self.high_value)
        active_rect = QRect(low_x, groove_y, high_x - low_x, self.groove_height)
        
        painter.setBrush(QBrush(QColor("#4ADE80")))
        painter.drawRoundedRect(active_rect, self.groove_height // 2, self.groove_height // 2)
        
        # Draw handles
        low_handle_rect = self.get_handle_rect(self.low_value)
        high_handle_rect = self.get_handle_rect(self.high_value)
        
        # Low handle
        painter.setBrush(QBrush(QColor("#4ADE80")))
        painter.drawEllipse(low_handle_rect)
        
        # High handle
        painter.setBrush(QBrush(QColor("#4ADE80")))
        painter.drawEllipse(high_handle_rect)
        
        # Handle borders
        painter.setPen(QPen(QColor("#22C55E"), 2))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(low_handle_rect)
        painter.drawEllipse(high_handle_rect)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            pos = event.pos()
            low_handle = self.get_handle_rect(self.low_value)
            high_handle = self.get_handle_rect(self.high_value)
            
            # Check which handle is clicked
            if low_handle.contains(pos):
                self.dragging_low = True
            elif high_handle.contains(pos):
                self.dragging_high = True
            else:
                # Click on groove - move nearest handle
                click_value = self.pixel_to_value(pos.x())
                low_distance = abs(click_value - self.low_value)
                high_distance = abs(click_value - self.high_value)
                
                if low_distance < high_distance:
                    self.low_value = click_value
                    self.dragging_low = True
                else:
                    self.high_value = click_value
                    self.dragging_high = True
                
                self.ensure_order()
                self.update()
                self.rangeChanged.emit(self.low_value, self.high_value)
    
    def mouseMoveEvent(self, event):
        if self.dragging_low or self.dragging_high:
            new_value = self.pixel_to_value(event.pos().x())
            
            if self.dragging_low:
                self.low_value = new_value
            elif self.dragging_high:
                self.high_value = new_value
            
            self.ensure_order()
            self.update()
            self.rangeChanged.emit(self.low_value, self.high_value)
    
    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.dragging_low = False
            self.dragging_high = False
    
    def ensure_order(self):
        """Ensure low_value <= high_value"""
        if self.low_value > self.high_value:
            self.low_value, self.high_value = self.high_value, self.low_value
            # Switch dragging states if needed
            if self.dragging_low:
                self.dragging_low = False
                self.dragging_high = True
            elif self.dragging_high:
                self.dragging_high = False
                self.dragging_low = True

class ModernButton(QPushButton):
    def __init__(self, text, primary=False):
        super().__init__(text)
        if primary:
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                              stop:0 #6366F1, stop:1 #8B5CF6);
                    color: white;
                    border: none;
                    padding: 12px 20px;
                    border-radius: 8px;
                    font-weight: 600;
                    font-size: 14px;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                              stop:0 #5B60F0, stop:1 #7C3AED);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                                              stop:0 #4F46E5, stop:1 #6D28D9);
                }
            """)
        else:
            self.setStyleSheet("""
                QPushButton {
                    background: #374151;
                    color: #D1D5DB;
                    border: 1px solid #4B5563;
                    padding: 8px 16px;
                    border-radius: 6px;
                    font-weight: 500;
                    font-size: 12px;
                }
                QPushButton:hover {
                    background: #4B5563;
                    color: #F3F4F6;
                }
                QPushButton:pressed {
                    background: #374151;
                }
            """)

class ToggleButton(QWidget):
    toggled = pyqtSignal(str)
    
    def __init__(self, options):
        super().__init__()
        self.options = options
        self.current = options[0]
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)
        
        self.buttons = []
        for i, option in enumerate(options):
            btn = QPushButton(option)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, opt=option: self.set_active(opt))
            
            if i == 0:
                btn.setChecked(True)
                btn.setStyleSheet("""
                    QPushButton {
                        background: #6366F1;
                        color: white;
                        border: none;
                        padding: 8px 20px;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 14px;
                    }
                """)
            else:
                btn.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        color: #9CA3AF;
                        border: none;
                        padding: 8px 20px;
                        border-radius: 6px;
                        font-weight: 500;
                        font-size: 14px;
                    }
                    QPushButton:hover {
                        color: #D1D5DB;
                        background: #374151;
                    }
                """)
            
            self.buttons.append(btn)
            layout.addWidget(btn)
    
    def set_active(self, option):
        self.current = option
        for i, btn in enumerate(self.buttons):
            if self.options[i] == option:
                btn.setChecked(True)
                btn.setStyleSheet("""
                    QPushButton {
                        background: #6366F1;
                        color: white;
                        border: none;
                        padding: 8px 20px;
                        border-radius: 6px;
                        font-weight: 600;
                        font-size: 14px;
                    }
                """)
            else:
                btn.setChecked(False)
                btn.setStyleSheet("""
                    QPushButton {
                        background: transparent;
                        color: #9CA3AF;
                        border: none;
                        padding: 8px 20px;
                        border-radius: 6px;
                        font-weight: 500;
                        font-size: 14px;
                    }
                    QPushButton:hover {
                        color: #D1D5DB;
                        background: #374151;
                    }
                """)
        self.toggled.emit(option)

class ImageProcessingApp(QMainWindow, backenhandler):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Processing Studio")
        self.setGeometry(0, 0, 1920, 1080)
        
        # Set dark theme
        self.setStyleSheet("""
            QMainWindow {
                background-color: #111827;
                color: #F9FAFB;
            }
        """)
        
        # Image variables
        self.current_image = None
        self.original_image = None
        self.color_mode = "BGR"
        self.camera = None
        
        self.range_color_bgr = (0, 255, 0, 255, 0, 255)  # Default BGR range
        self.range_color_hsv = (0, 179, 0, 255, 0, 255)  # Default HSV range
        self.percentage = 0.00
        
        self.initUI()
        self.connect_signals()
        
    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content area
        content_area = self.create_content_area()
        main_layout.addWidget(content_area)
        
    def create_sidebar(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(300)
        sidebar.setStyleSheet("""
            QWidget {
                background-color: #1F2937;
                border-right: 1px solid #374151;
            }
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(20, 30, 20, 30)
        layout.setSpacing(30)
        
        # Logo
        logo = QLabel("✱ Goldeneye")
        logo.setStyleSheet("""
            color: #fec00d;
            font-size: 24px;
            font-weight: 700;
            margin-bottom: 20px;
        """)
        layout.addWidget(logo)
        
        # Capture button
        self.capture_btn = ModernButton("📷 Capture Image", primary=True)
        self.capture_btn.clicked.connect(self.capture_from_camera)
        layout.addWidget(self.capture_btn)
        
        # Image Mode section
        mode_label = QLabel("🖼 Sole Type")
        mode_label.setStyleSheet("""
            color: #D1D5DB;
            font-size: 16px;
            font-weight: 600;
            margin: 20px 0 15px 0;
        """)
        layout.addWidget(mode_label)
        
        self.mode_toggle = ToggleButton(["WHITE", "BLACK"])
        self.mode_toggle.toggled.connect(self.on_mode_changed)
        layout.addWidget(self.mode_toggle)
        
        # Controls section
        controls_label = QLabel("⚙ Color Configuration")
        controls_label.setStyleSheet("""
            color: #D1D5DB;
            font-size: 16px;
            font-weight: 600;
            margin: 30px 0 20px 0;
        """)
        layout.addWidget(controls_label)
        
        # Sliders container
        self.sliders_container = QWidget()
        self.sliders_layout = QVBoxLayout(self.sliders_container)
        self.sliders_layout.setContentsMargins(0, 0, 0, 0)
        
        # BGR Sliders
        self.create_bgr_sliders()
        
        layout.addWidget(self.sliders_container)

        # General information
        summary_label = QLabel("📊 General information")
        summary_label.setStyleSheet("""
            color: #D1D5DB;
            font-size: 16px;
            font-weight: 600;
            margin: 30px 0 20px 0;
        """)
        layout.addWidget(summary_label)
        
        # Summary info
        self.create_summary_info(layout)
        
        layout.addStretch()
        return sidebar
        
    def create_bgr_sliders(self):
        # Clear existing sliders
        for i in reversed(range(self.sliders_layout.count())):
            self.sliders_layout.itemAt(i).widget().setParent(None)
        
        if self.color_mode == "BGR":
            print("Creating BGR sliders")
            print("Range BGR", self.range_color_bgr)
            self.b_range_slider = RangeSlider("Blue Range", 0, 255, self.range_color_bgr[0], self.range_color_bgr[1])
            self.g_range_slider = RangeSlider("Green Range", 0, 255, self.range_color_bgr[2], self.range_color_bgr[3])
            self.r_range_slider = RangeSlider("Red Range", 0, 255, self.range_color_bgr[4], self.range_color_bgr[5])

            self.sliders_layout.addWidget(self.b_range_slider)
            self.sliders_layout.addWidget(self.g_range_slider)
            self.sliders_layout.addWidget(self.r_range_slider)
            
            # Connect signals
            self.b_range_slider.rangeChanged.connect(self.update_primer_image)
            self.g_range_slider.rangeChanged.connect(self.update_primer_image)
            self.r_range_slider.rangeChanged.connect(self.update_primer_image)

        else:  # HSV
            print("Creating HSV sliders")
            print("Range HSV", self.range_color_hsv)
            self.h_range_slider = RangeSlider("Hue Range", 0, 179, self.range_color_hsv[0], self.range_color_hsv[1])
            self.s_range_slider = RangeSlider("Saturation Range", 0, 255, self.range_color_hsv[2], self.range_color_hsv[3])
            self.v_range_slider = RangeSlider("Value Range", 0, 255, self.range_color_hsv[4], self.range_color_hsv[5])

            self.sliders_layout.addWidget(self.h_range_slider)
            self.sliders_layout.addWidget(self.s_range_slider)
            self.sliders_layout.addWidget(self.v_range_slider)
            
            # Connect signals
            self.h_range_slider.rangeChanged.connect(self.update_primer_image)
            self.s_range_slider.rangeChanged.connect(self.update_primer_image)
            self.v_range_slider.rangeChanged.connect(self.update_primer_image)

    def create_summary_info(self, layout):
        summary_widget = QWidget()
        summary_layout = QVBoxLayout(summary_widget)
        summary_layout.setSpacing(15)
        
        # Total Area
        total_area_container = QHBoxLayout()
        total_icon = QLabel("🏷")
        total_icon.setStyleSheet("color: #9CA3AF; font-size: 14px;")
        total_label = QLabel("Total Area:")
        total_label.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        self.total_value = QLabel(" px²")
        self.total_value.setStyleSheet("color: #F3F4F6; font-size: 12px; font-weight: 600;")
        
        total_area_container.addWidget(total_icon)
        total_area_container.addWidget(total_label)
        total_area_container.addStretch()
        total_area_container.addWidget(self.total_value)
        
        # Percentage
        percent_container = QHBoxLayout()
        percent_icon = QLabel("📈")
        percent_icon.setStyleSheet("color: #9CA3AF; font-size: 14px;")
        percent_label = QLabel("% Primer Over Total:")
        percent_label.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        self.percent_value = QLabel("0.00%")
        self.percent_value.setStyleSheet("color: #F3F4F6; font-size: 12px; font-weight: 600;")
        
        percent_container.addWidget(percent_icon)
        percent_container.addWidget(percent_label)
        percent_container.addStretch()
        percent_container.addWidget(self.percent_value)
        
        # Threshold
        threshold_container = QHBoxLayout()
        threshold_icon = QLabel("📐")
        threshold_icon.setStyleSheet("color: #9CA3AF; font-size: 14px;")
        threshold_label = QLabel("Threshold Value:")
        threshold_label.setStyleSheet("color: #9CA3AF; font-size: 12px;")
        self.threshold_value = QLabel("50")
        self.threshold_value.setStyleSheet("color: #F3F4F6; font-size: 12px; font-weight: 600;")
        
        threshold_container.addWidget(threshold_icon)
        threshold_container.addWidget(threshold_label)
        threshold_container.addStretch()
        threshold_container.addWidget(self.threshold_value)

        # Threshold slider
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(0, 100)
        self.threshold_slider.setValue(50)
        self.threshold_slider.setStyleSheet("""
            QSlider {
                background: #374151;
                height: 8px;
            }
            QSlider::handle {
                background: #F3F4F6;
                border: 1px solid #9CA3AF;
                border-radius: 4px;
                width: 16px;
                margin: -4px 0;
            }
        """)
        self.threshold_slider.valueChanged.connect(self.update_threshold_value)

        # Result
        self.result_label = QLabel("")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setStyleSheet("color: #F3F4F6; font-size: 30px; font-weight: 2000;")

        summary_layout.addLayout(total_area_container)
        summary_layout.addLayout(percent_container)
        summary_layout.addLayout(threshold_container)
        summary_layout.addWidget(self.threshold_slider)
        summary_layout.addWidget(self.result_label)

        layout.addWidget(summary_widget)
    
    def create_content_area(self):
        content = QWidget()
        content.setStyleSheet("background-color: #111827;")
        
        layout = QVBoxLayout(content)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Image display area
        self.image_container = QWidget()
        self.image_container.setStyleSheet("""
            QWidget {
                background-color: #1F2937;
                border-radius: 12px;
                border: 1px solid #374151;
            }
        """)
        
        image_layout = QVBoxLayout(self.image_container)
        image_layout.setContentsMargins(20, 20, 20, 20)
        
        # Navigation arrows and image
        nav_layout = QHBoxLayout()
        
        # Left arrow
        left_arrow = QPushButton("‹")
        left_arrow.setFixedSize(40, 40)
        left_arrow.setStyleSheet("""
            QPushButton {
                background: #374151;
                color: #9CA3AF;
                border: none;
                border-radius: 20px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #4B5563;
                color: #D1D5DB;
            }
        """)
        
        # Image label
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setMinimumSize(1200, 700)
        self.image_label.setStyleSheet("""
            QLabel {
                background-color: #111827;
                border-radius: 8px;
                border: 2px dashed #374151;
                color: #6B7280;
                font-size: 16px;
            }
        """)
        self.image_label.setText("Click 'Capture Image' to start\nor drag and drop an image here")
        
        # Right arrow
        right_arrow = QPushButton("›")
        right_arrow.setFixedSize(40, 40)
        right_arrow.setStyleSheet("""
            QPushButton {
                background: #374151;
                color: #9CA3AF;
                border: none;
                border-radius: 20px;
                font-size: 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #4B5563;
                color: #D1D5DB;
            }
        """)
        
        # nav_layout.addWidget(left_arrow)
        nav_layout.addWidget(self.image_label, 1)
        # nav_layout.addWidget(right_arrow)
        
        image_layout.addLayout(nav_layout)
        
        layout.addWidget(self.image_container)
        
        # Bottom controls
        bottom_controls = QHBoxLayout()
        bottom_controls.setContentsMargins(0, 20, 0, 0)
        
        load_btn = ModernButton("Load Image")
        load_btn.clicked.connect(self.load_image)
        bottom_controls.addWidget(load_btn)
        
        save_btn = ModernButton("Save Image")
        save_btn.clicked.connect(self.save_image)
        bottom_controls.addWidget(save_btn)
        
        # reset_btn = ModernButton("Reset")
        # reset_btn.clicked.connect(self.reset_image)
        # bottom_controls.addWidget(reset_btn)
        
        bottom_controls.addStretch()
        
        layout.addLayout(bottom_controls)
        
        return content
    
    def connect_signals(self):
        pass  # Signals are connected in create methods
    
    def on_mode_changed(self, mode):
        if mode == "WHITE":
            self.color_mode = "BGR"
        else:
            self.color_mode = "HSV"
        print(f"Color mode changed to: {self.color_mode}")
        # Update controls label
        # controls_label = self.findChild(QLabel)
        # if controls_label and "Controls" in controls_label.text():
        #     controls_label.setText(f"⚙ {self.color_mode} Controls")
        
        self.create_bgr_sliders()
        # self.get_color_filter()
    
    def load_image(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Load Image", "", 
            "Image files (*.jpg *.jpeg *.png *.bmp *.tiff)"
        )
        if file_path:
            image = cv2.imread(file_path)
            color_filter = self.get_color_filter()
            self.current_image = self.handleLoadImage(image, color_filter[0], color_filter[1], color_filter[2], color_filter[3], color_filter[4], color_filter[5], mode=self.color_mode)
            self.display_image(self.current_image)
            self.update_image_info()
    
    def save_image(self):
        if self.current_image is not None:
            file_path, _ = QFileDialog.getSaveFileName(
                self, "Save Image", "", 
                "PNG files (*.png);;JPEG files (*.jpg);;All files (*.*)"
            )
            if file_path:
                cv2.imwrite(file_path, self.current_image)
    
    def reset_image(self):
        if self.original_image is not None:
            self.current_image = self.original_image.copy()
            self.display_image(self.current_image)
            self.update_image_info()
    
    def capture_from_camera(self):
        color_filter = self.get_color_filter()

        frame = self.capImageCamera(color_filter[0], color_filter[1], color_filter[2], color_filter[3], color_filter[4], color_filter[5], mode=self.color_mode)
        if frame is not None:
            self.original_image = frame.copy()
            self.current_image = frame.copy()
            
            self.display_image(self.current_image)
            self.update_image_info()
        else:
            QMessageBox.warning(self, "Camera Error", "Could not access camera")
    
    def get_color_filter(self):

        try:
            if self.color_mode == "BGR":
                # Get min and max values from range sliders
                b_min, b_max = self.b_range_slider.get_values()
                g_min, g_max = self.g_range_slider.get_values()
                r_min, r_max = self.r_range_slider.get_values()
                print(f"Applying BGR filter: {b_min}, {b_max}, {g_min}, {g_max}, {r_min}, {r_max}")
                self.range_color_bgr = (b_min, b_max, g_min, g_max, r_min, r_max)
                return self.range_color_bgr

            else:  # HSV
                h_min, h_max = self.h_range_slider.get_values()
                s_min, s_max = self.s_range_slider.get_values()
                v_min, v_max = self.v_range_slider.get_values()
                print(f"Applying HSV filter: {h_min}, {h_max}, {s_min}, {s_max}, {v_min}, {v_max}")
                self.range_color_hsv = (h_min, h_max, s_min, s_max, v_min, v_max)
                return self.range_color_hsv

        except Exception as e:
            print(f"Filter error: {e}")  # Debug info

    def update_primer_image(self):
        # Get color filter values
        color_filter = self.get_color_filter()
        print(color_filter)
        if color_filter is None:
            return
        
        if self.current_image is None:
            return

        if self.color_mode == "BGR":
        # Apply primer detection
            self.current_image = self.getImagePrimer_bgr(color_filter[0], color_filter[1], color_filter[2], color_filter[3], color_filter[4], color_filter[5])
        else:  # HSV
            self.current_image = self.getImagePrimer_hsv(color_filter[0], color_filter[1], color_filter[2], color_filter[3], color_filter[4], color_filter[5])

        # cv2.imwrite("primer_detected.png", self.current_image)
        self.display_image(self.current_image)
        self.update_image_info()

    def display_image(self, image):
        print("Displaying image")
        if image is None:
            return
        
        height, width, channel = image.shape
        bytes_per_line = channel * width

        # Convert to QImage
        q_image = QImage(image.tobytes(), width, height, bytes_per_line, QImage.Format_RGB888).rgbSwapped()

        # Scale to fit label
        label_size = self.image_label.size()
        pixmap = QPixmap.fromImage(q_image)
        scaled_pixmap = pixmap.scaled(label_size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        
        self.image_label.setPixmap(scaled_pixmap)
    
    def update_image_info(self):
        if self.current_image is None:
            return
        
        # Calculate image statistics
        gray = cv2.cvtColor(self.current_image, cv2.COLOR_BGR2GRAY)
        total_pixels = np.count_nonzero(gray)
        self.percentage = (self.primer_pixels / total_pixels) * 100 if total_pixels > 0 else 0

        # Update UI
        self.total_value.setText(f"{total_pixels:,} px²")
        self.percent_value.setText(f"{self.percentage:.2f}%")
        self.update_result_label()

    def update_threshold_value(self):
        self.threshold_value.setText(f"{self.threshold_slider.value():.0f}")
        self.update_result_label()

    def update_result_label(self):
        if self.percentage >= float(self.threshold_value.text()):
            self.result_label.setText("PASS")
            self.result_label.setStyleSheet("color: #22C55E; font-size: 30px; font-weight: 2000;")
        else:
            self.result_label.setText("FAIL")
            self.result_label.setStyleSheet("color: #EF4444; font-size: 30px; font-weight: 2000;")

    def closeEvent(self, event):
        if self.camera:
            self.camera.release()
        event.accept()

def main_ui():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    window = ImageProcessingApp()
    window.show()
    
    sys.exit(app.exec_())

# if __name__ == "__main__":
#     main()