# =========================================================
# DESKTOP EFFECT APP - ULTRA LIGHT FULL VERSION
# DESKTOPSNOWOK STYLE
# SYSTEM TRAY + STARTUP + SQUASH MODE
# LOW CPU + LOW RAM
# =========================================================
#
# REQUIRE:
# pip install PyQt5
#
# BUILD:
#
# py -3.14 -m PyInstaller --clean --noconfirm ^
# --onefile ^
# --windowed ^
# --icon=icon.ico ^
# --add-data "assets;assets" ^
# --name DesktopEffect ^
# ant.py
#
# =========================================================

import sys
import os
import math
import random
import winreg

from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QSlider,
    QFileDialog,
    QComboBox,
    QSystemTrayIcon,
    QMenu,
    QAction
)

from PyQt5.QtCore import (
    Qt,
    QTimer,
    QSize,
    QRect
)

from PyQt5.QtGui import (
    QPainter,
    QPixmap,
    QMovie,
    QTransform,
    QIcon
)

# =========================================================
# RESOURCE PATH
# =========================================================

def resource_path(relative_path):

    try:
        base_path = sys._MEIPASS

    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# =========================================================
# DEFAULT MEDIA
# =========================================================

DEFAULT_MEDIA = [
    "assets/sakura.gif",
    "assets/butterfly.gif",
    "assets/cat.gif",
    "assets/icon.png"
]

# =========================================================
# FIND MEDIA
# =========================================================

def find_default_media():

    random.shuffle(DEFAULT_MEDIA)

    for file_name in DEFAULT_MEDIA:

        full = resource_path(file_name)

        if os.path.exists(full):
            return full

    return None

# =========================================================
# FPS
# =========================================================

FPS = 30
TIMER_MS = int(1000 / FPS)

# =========================================================
# PARTICLE
# =========================================================

class Particle:

    def __init__(self, w, h, speed):

        self.w = w
        self.h = h

        self.x = random.uniform(0, w)
        self.y = random.uniform(0, h)

        self.speed = speed

        self.angle = random.uniform(
            0,
            math.pi * 2
        )

        self.dx = math.cos(self.angle) * speed
        self.dy = math.sin(self.angle) * speed

        self.change_timer = random.randint(10, 60)

        self.dead = False
        self.dead_timer = 0

    # =====================================================
    # MOVE
    # =====================================================

    def move(self, mode):

        if self.dead:

            self.dead_timer -= 1

            # HẾT THỜI GIAN -> HỒI SINH

            if self.dead_timer <= 0:

                self.dead = False

                self.x = random.uniform(0, self.w)
                self.y = random.uniform(0, self.h)

                self.angle = random.uniform(
                    0,
                    math.pi * 2
                )

            return

        # =================================================
        # KIẾN BÒ
        # =================================================

        if mode == "Kiến Bò":

            self.change_timer -= 1

            if self.change_timer <= 0:

                self.angle += random.uniform(
                    -1.5,
                    1.5
                )

                self.change_timer = random.randint(
                    10,
                    50
                )

            self.angle += random.uniform(
                -0.05,
                0.05
            )

            self.dx = math.cos(
                self.angle
            ) * self.speed

            self.dy = math.sin(
                self.angle
            ) * self.speed

        # =================================================
        # RANDOM
        # =================================================

        elif mode == "Ngẫu Nhiên":

            self.dx += random.uniform(
                -0.5,
                0.5
            )

            self.dy += random.uniform(
                -0.5,
                0.5
            )

        # =================================================
        # CRAZY
        # =================================================

        elif mode == "Điên Loạn":

            self.dx += random.uniform(
                -2,
                2
            )

            self.dy += random.uniform(
                -2,
                2
            )

        # =================================================
        # CIRCLE
        # =================================================

        elif mode == "Xoay Tròn":

            self.angle += 0.1

            self.dx = math.cos(
                self.angle
            ) * self.speed

            self.dy = math.sin(
                self.angle
            ) * self.speed

        # =================================================
        # RAIN
        # =================================================

        elif mode == "Mưa Rơi":

            self.dy += 0.3

            if self.dy > self.speed * 2:

                self.dy = self.speed * 2

        # =================================================
        # FLOAT
        # =================================================

        elif mode == "Bay Lượn":

            self.dy = math.sin(
                self.x * 0.03
            ) * 3

        # =================================================
        # LIMIT
        # =================================================

        limit = self.speed * 2

        self.dx = max(
            min(self.dx, limit),
            -limit
        )

        self.dy = max(
            min(self.dy, limit),
            -limit
        )

        # =================================================
        # MOVE
        # =================================================

        self.x += self.dx
        self.y += self.dy

        # =================================================
        # LOOP
        # =================================================

        if self.x < -100:
            self.x = self.w + 50

        elif self.x > self.w + 100:
            self.x = -50

        if self.y < -100:
            self.y = self.h + 50

        elif self.y > self.h + 100:
            self.y = -50

# =========================================================
# OVERLAY
# =========================================================

class OverlayWindow(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )

        self.setAttribute(
            Qt.WA_TranslucentBackground
        )

        self.setAttribute(
            Qt.WA_TransparentForMouseEvents,
            False
        )

        screen = QApplication.primaryScreen().geometry()

        self.screen_w = screen.width()
        self.screen_h = screen.height()

        self.setGeometry(
            0,
            0,
            self.screen_w,
            self.screen_h
        )

        # =================================================
        # SETTINGS
        # =================================================

        self.enabled = True

        self.count = 25
        self.size = 64
        self.speed = 4

        self.opacity = 1.0

        self.mode = "Bay Lượn"

        self.rotate = False
        self.squash_mode = False

        # =================================================
        # IMAGE
        # =================================================

        self.pixmap = None
        self.movie = None

        self.rotation_cache = {}

        default_media = find_default_media()

        if default_media:

            self.load_media(default_media)

        # =================================================
        # PARTICLES
        # =================================================

        self.create_particles()

        # =================================================
        # TIMER
        # =================================================

        self.timer = QTimer()

        self.timer.timeout.connect(
            self.update_scene
        )

        self.timer.start(TIMER_MS)

    # =====================================================
    # CREATE PARTICLES
    # =====================================================

    def create_particles(self):

        self.particles = [

            Particle(
                self.screen_w,
                self.screen_h,
                self.speed
            )

            for _ in range(self.count)

        ]

    # =====================================================
    # LOAD MEDIA
    # =====================================================

    def load_media(self, path):

        self.rotation_cache.clear()

        if path.lower().endswith(".gif"):

            self.movie = QMovie(path)

            self.movie.setCacheMode(
                QMovie.CacheNone
            )

            self.movie.setScaledSize(
                QSize(
                    self.size,
                    self.size
                )
            )

            self.movie.start()

            self.pixmap = None

        else:

            self.movie = None

            pix = QPixmap(path)

            if pix.isNull():
                return

            self.pixmap = pix

    # =====================================================
    # UPDATE
    # =====================================================

    def update_scene(self):

        if not self.enabled:
            return

        if not self.isVisible():
            return

        for p in self.particles:

            p.speed = self.speed

            p.move(self.mode)

        self.update()

    # =====================================================
    # CLICK
    # =====================================================

    def mousePressEvent(self, event):

        if not self.squash_mode:
            return

        mx = event.x()
        my = event.y()

        for p in self.particles:

            if p.dead:
                continue

            rect = QRect(
                int(p.x),
                int(p.y),
                self.size,
                self.size
            )

            if rect.contains(mx, my):

                p.dead = True
                p.dead_timer = FPS * 3

                break

    # =====================================================
    # PAINT
    # =====================================================

    def paintEvent(self, event):

        if not self.enabled:
            return

        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.Antialiasing,
            False
        )

        painter.setRenderHint(
            QPainter.SmoothPixmapTransform,
            False
        )

        painter.setOpacity(
            self.opacity
        )

        # =================================================
        # FRAME
        # =================================================

        if self.movie:

            frame = self.movie.currentPixmap()

        else:

            frame = self.pixmap

        if frame is None:
            return

        # =================================================
        # DRAW
        # =================================================

        for p in self.particles:

            draw_frame = frame

            if self.rotate:

                angle = math.degrees(
                    math.atan2(
                        p.dy,
                        p.dx
                    )
                )

                cache_key = round(angle / 10) * 10

                if cache_key in self.rotation_cache:

                    draw_frame = self.rotation_cache[
                        cache_key
                    ]

                else:

                    transform = QTransform()

                    transform.rotate(cache_key)

                    draw_frame = frame.transformed(
                        transform,
                        Qt.FastTransformation
                    )

                    self.rotation_cache[
                        cache_key
                    ] = draw_frame

            # =============================================
            # DEAD
            # =============================================

            if p.dead:

                painter.drawPixmap(
                    int(p.x),
                    int(p.y + self.size // 3),
                    self.size,
                    self.size // 3,
                    draw_frame
                )

            else:

                painter.drawPixmap(
                    int(p.x),
                    int(p.y),
                    self.size,
                    self.size,
                    draw_frame
                )

# =========================================================
# CONTROL PANEL
# =========================================================

class ControlPanel(QWidget):

    def __init__(self, overlay):

        super().__init__()

        self.overlay = overlay

        self.setWindowTitle(
            "Desktop Effect"
        )

        self.setFixedSize(
            420,
            640
        )

        # =================================================
        # STYLE
        # =================================================

        self.setStyleSheet("""

        QWidget{
            background:#202020;
            color:white;
            font-family:'Segoe UI';
            font-size:13px;
        }

        QPushButton{
            background:#2b2b2b;
            border:1px solid #3d3d3d;
            padding:10px;
            border-radius:12px;
        }

        QPushButton:hover{
            background:#404040;
        }

        QComboBox{
            background:#2b2b2b;
            padding:8px;
            border-radius:8px;
        }

        QSlider::groove:horizontal{
            background:#333;
            height:6px;
            border-radius:3px;
        }

        QSlider::handle:horizontal{
            background:#00bfff;
            width:14px;
            margin:-5px 0;
            border-radius:7px;
        }

        """)

        layout = QVBoxLayout()

        # =================================================
        # COUNT
        # =================================================

        self.count_label = QLabel()

        self.count_slider = QSlider(
            Qt.Horizontal
        )

        self.count_slider.setMinimum(1)
        self.count_slider.setMaximum(150)

        self.count_slider.setValue(
            self.overlay.count
        )

        self.count_slider.valueChanged.connect(
            self.change_count
        )

        # =================================================
        # SPEED
        # =================================================

        self.speed_label = QLabel()

        self.speed_slider = QSlider(
            Qt.Horizontal
        )

        self.speed_slider.setMinimum(1)
        self.speed_slider.setMaximum(20)

        self.speed_slider.setValue(
            self.overlay.speed
        )

        self.speed_slider.valueChanged.connect(
            self.change_speed
        )

        # =================================================
        # SIZE
        # =================================================

        self.size_label = QLabel()

        self.size_slider = QSlider(
            Qt.Horizontal
        )

        self.size_slider.setMinimum(16)
        self.size_slider.setMaximum(256)

        self.size_slider.setValue(
            self.overlay.size
        )

        self.size_slider.valueChanged.connect(
            self.change_size
        )

        # =================================================
        # OPACITY
        # =================================================

        self.opacity_label = QLabel()

        self.opacity_slider = QSlider(
            Qt.Horizontal
        )

        self.opacity_slider.setMinimum(10)
        self.opacity_slider.setMaximum(100)

        self.opacity_slider.setValue(100)

        self.opacity_slider.valueChanged.connect(
            self.change_opacity
        )

        # =================================================
        # MODE
        # =================================================

        mode_text = QLabel(
            "Chế Độ Di Chuyển"
        )

        self.mode_combo = QComboBox()

        self.mode_combo.addItems([
            "Kiến Bò",
            "Ngẫu Nhiên",
            "Điên Loạn",
            "Xoay Tròn",
            "Mưa Rơi",
            "Bay Lượn"
        ])

        self.mode_combo.currentTextChanged.connect(
            self.change_mode
        )

        # =================================================
        # BUTTONS
        # =================================================

        btn_layout = QHBoxLayout()

        self.toggle_btn = QPushButton(
            "Bật / Tắt"
        )

        self.toggle_btn.clicked.connect(
            self.toggle_overlay
        )

        self.rotate_btn = QPushButton(
            "Xoay OFF"
        )

        self.rotate_btn.clicked.connect(
            self.toggle_rotate
        )

        btn_layout.addWidget(
            self.toggle_btn
        )

        btn_layout.addWidget(
            self.rotate_btn
        )

        # =================================================
        # IMAGE
        # =================================================

        self.image_btn = QPushButton(
            "Đổi Ảnh / GIF"
        )

        self.image_btn.clicked.connect(
            self.change_media
        )

        # =================================================
        # STARTUP
        # =================================================

        self.startup_btn = QPushButton()

        self.startup_btn.clicked.connect(
            self.toggle_startup
        )

        # =================================================
        # SQUASH
        # =================================================

        self.squash_btn = QPushButton(
            "Đập Gián: OFF"
        )

        self.squash_btn.clicked.connect(
            self.toggle_squash_mode
        )

        # =================================================
        # EXIT
        # =================================================

        self.exit_btn = QPushButton(
            "Thoát"
        )

        self.exit_btn.clicked.connect(
            QApplication.quit
        )

        # =================================================
        # ADD
        # =================================================

        layout.addWidget(
            self.count_label
        )

        layout.addWidget(
            self.count_slider
        )

        layout.addWidget(
            self.speed_label
        )

        layout.addWidget(
            self.speed_slider
        )

        layout.addWidget(
            self.size_label
        )

        layout.addWidget(
            self.size_slider
        )

        layout.addWidget(
            self.opacity_label
        )

        layout.addWidget(
            self.opacity_slider
        )

        layout.addWidget(
            mode_text
        )

        layout.addWidget(
            self.mode_combo
        )

        layout.addSpacing(20)

        layout.addLayout(
            btn_layout
        )

        layout.addWidget(
            self.image_btn
        )

        layout.addWidget(
            self.startup_btn
        )

        layout.addWidget(
            self.squash_btn
        )

        layout.addWidget(
            self.exit_btn
        )

        self.setLayout(layout)

        self.update_labels()

        self.update_startup_button()

        # =================================================
        # TRAY
        # =================================================

        self.tray = QSystemTrayIcon(
            self
        )

        icon = QIcon(
            resource_path(
                "assets/icon.png"
            )
        )

        if not icon.isNull():

            self.tray.setIcon(icon)

        tray_menu = QMenu()

        show_action = QAction(
            "Hiện",
            self
        )

        hide_action = QAction(
            "Ẩn",
            self
        )

        quit_action = QAction(
            "Thoát",
            self
        )

        show_action.triggered.connect(
            self.showNormal
        )

        hide_action.triggered.connect(
            self.hide
        )

        quit_action.triggered.connect(
            QApplication.quit
        )

        tray_menu.addAction(
            show_action
        )

        tray_menu.addAction(
            hide_action
        )

        tray_menu.addSeparator()

        tray_menu.addAction(
            quit_action
        )

        self.tray.setContextMenu(
            tray_menu
        )

        self.tray.show()

    # =====================================================
    # LABELS
    # =====================================================

    def update_labels(self):

        self.count_label.setText(
            f"Số Lượng: {self.overlay.count}"
        )

        self.speed_label.setText(
            f"Tốc Độ: {self.overlay.speed}"
        )

        self.size_label.setText(
            f"Kích Thước: {self.overlay.size}px"
        )

        self.opacity_label.setText(
            f"Độ Trong Suốt: {int(self.overlay.opacity * 100)}%"
        )

    # =====================================================
    # EVENTS
    # =====================================================

    def change_count(self, value):

        self.overlay.count = value

        self.overlay.create_particles()

        self.update_labels()

    def change_speed(self, value):

        self.overlay.speed = value

        self.update_labels()

    def change_size(self, value):

        self.overlay.size = value

        self.update_labels()

    def change_opacity(self, value):

        self.overlay.opacity = value / 100

        self.update_labels()

    def change_mode(self, text):

        self.overlay.mode = text

    # =====================================================
    # TOGGLE
    # =====================================================

    def toggle_overlay(self):

        if self.overlay.isVisible():

            self.overlay.hide()

            self.toggle_btn.setText(
                "Hiệu Ứng OFF"
            )

        else:

            self.overlay.show()

            self.toggle_btn.setText(
                "Hiệu Ứng ON"
            )

    # =====================================================
    # ROTATE
    # =====================================================

    def toggle_rotate(self):

        self.overlay.rotate = (
            not self.overlay.rotate
        )

        if self.overlay.rotate:

            self.rotate_btn.setText(
                "Xoay ON"
            )

        else:

            self.rotate_btn.setText(
                "Xoay OFF"
            )

    # =====================================================
    # MEDIA
    # =====================================================

    def change_media(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn Ảnh / GIF",
            "",
            "Media (*.png *.jpg *.jpeg *.gif)"
        )

        if file_path:

            self.overlay.load_media(
                file_path
            )

    # =====================================================
    # CLOSE
    # =====================================================

    def closeEvent(self, event):

        event.ignore()

        self.hide()

        self.tray.showMessage(
            "Desktop Effect",
            "Ứng dụng đang chạy nền..."
        )

    # =====================================================
    # STARTUP CHECK
    # =====================================================

    def is_startup_enabled(self):

        app_name = "DesktopEffect"

        try:

            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Run"
            )

            winreg.QueryValueEx(
                key,
                app_name
            )

            winreg.CloseKey(key)

            return True

        except:

            return False

    # =====================================================
    # UPDATE BUTTON
    # =====================================================

    def update_startup_button(self):

        if self.is_startup_enabled():

            self.startup_btn.setText(
                "Khởi Động Cùng Windows: ON"
            )

        else:

            self.startup_btn.setText(
                "Khởi Động Cùng Windows: OFF"
            )

    # =====================================================
    # STARTUP
    # =====================================================

    def toggle_startup(self):

        app_name = "DesktopEffect"

        if getattr(sys, 'frozen', False):

            app_path = f'"{sys.executable}"'

        else:

            script = os.path.abspath(
                sys.argv[0]
            )

            python_exe = sys.executable

            app_path = (
                f'"{python_exe}" "{script}"'
            )

        key_path = (
            r"Software\Microsoft\Windows\CurrentVersion\Run"
        )

        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            key_path,
            0,
            winreg.KEY_ALL_ACCESS
        )

        try:

            winreg.QueryValueEx(
                key,
                app_name
            )

            winreg.DeleteValue(
                key,
                app_name
            )

        except FileNotFoundError:

            winreg.SetValueEx(
                key,
                app_name,
                0,
                winreg.REG_SZ,
                app_path
            )

        finally:

            winreg.CloseKey(key)

        self.update_startup_button()

    # =====================================================
    # SQUASH MODE
    # =====================================================

    def toggle_squash_mode(self):

        self.overlay.squash_mode = (
            not self.overlay.squash_mode
        )

        if self.overlay.squash_mode:

            self.squash_btn.setText(
                "Đập Gián: ON"
            )

        else:

            self.squash_btn.setText(
                "Đập Gián: OFF"
            )

# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    QApplication.setAttribute(
        Qt.AA_EnableHighDpiScaling
    )

    QApplication.setAttribute(
        Qt.AA_UseHighDpiPixmaps
    )

    app = QApplication(sys.argv)

    app.setQuitOnLastWindowClosed(False)

    app.setWindowIcon(
        QIcon(
            resource_path(
                "assets/icon.png"
            )
        )
    )

    overlay = OverlayWindow()

    overlay.show()

    panel = ControlPanel(
        overlay
    )

    panel.show()

    sys.exit(app.exec_())