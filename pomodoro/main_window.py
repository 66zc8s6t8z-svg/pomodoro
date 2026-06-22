"""番茄钟主窗口"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QSystemTrayIcon, QMenu, QAction,
    QFrame
)
from PyQt5.QtCore import QTimer, Qt, QEasingCurve, QPropertyAnimation
from PyQt5.QtGui import QIcon, QFont, QColor

from .circular_progress import TomatoTimer


# 时间配置（秒）
WORK_DURATION = 25 * 60
SHORT_BREAK_DURATION = 5 * 60

# 主题色
TOMATO_RED   = "#D4695A"
TOMATO_LIGHT = "#E8A89E"
BG_PINK      = "#FDF2EF"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("番茄钟")
        self.setFixedSize(340, 620)

        # 状态
        self._total_seconds = WORK_DURATION
        self._remaining_seconds = WORK_DURATION
        self._is_running = False
        self._is_work_mode = True

        # 计时器（每秒触发）
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

        self._init_ui()
        self._init_tray()
        self._apply_style()
        self._update_display()

    # ───────────── UI 构建 ─────────────

    def _init_ui(self):
        central = QWidget()
        central.setObjectName("centralWidget")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 28)
        layout.setSpacing(0)

        # ── 顶部：标题选择按钮 ──
        self._btn_title = QPushButton("请选择专注标题  ›")
        self._btn_title.setObjectName("btnTitle")
        self._btn_title.setFixedHeight(44)
        self._btn_title.clicked.connect(self._on_title_click)
        layout.addWidget(self._btn_title)
        layout.addSpacing(12)

        # ── 番茄组件 ──
        self._tomato = TomatoTimer()
        layout.addWidget(self._tomato, alignment=Qt.AlignCenter)
        layout.addSpacing(16)

        # ── 模式标签 ──
        self._mode_label = QLabel("🍅 专注模式")
        self._mode_label.setFont(QFont("Helvetica Neue", 13, QFont.DemiBold))
        self._mode_label.setAlignment(Qt.AlignCenter)
        self._mode_label.setStyleSheet("color: " + TOMATO_RED + ";")
        layout.addWidget(self._mode_label)
        layout.addSpacing(20)

        # ── 主按钮：开始专注 ──
        self._btn_start = QPushButton("开始专注")
        self._btn_start.setObjectName("btnPrimary")
        self._btn_start.setFixedHeight(52)
        self._btn_start.clicked.connect(self._toggle_timer)
        layout.addWidget(self._btn_start)
        layout.addSpacing(10)

        # ── 重置按钮（小，低调） ──
        reset_layout = QHBoxLayout()
        reset_layout.setSpacing(8)
        self._btn_reset = QPushButton("↺ 重置")
        self._btn_reset.setObjectName("btnReset")
        self._btn_reset.setFixedSize(80, 32)
        self._btn_reset.clicked.connect(self._reset)
        reset_layout.addStretch()
        reset_layout.addWidget(self._btn_reset)
        reset_layout.addStretch()
        layout.addLayout(reset_layout)

        # ── 状态提示 ──
        layout.addSpacing(8)
        self._status_label = QLabel("点击「开始专注」开启 25 分钟专注")
        self._status_label.setAlignment(Qt.AlignCenter)
        self._status_label.setStyleSheet("color: #C0A09A; font-size: 12px;")
        layout.addWidget(self._status_label)
        layout.addStretch()

    def _init_tray(self):
        """系统托盘图标"""
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        self._tray = QSystemTrayIcon(self)
        from PyQt5.QtGui import QPixmap, QPainter
        pix = QPixmap(64, 64)
        pix.fill(QColor(0, 0, 0, 0))
        p = QPainter(pix)
        p.setFont(QFont("Arial", 40))
        p.setPen(QColor(TOMATO_RED))
        p.drawText(pix.rect(), Qt.AlignCenter, "🍅")
        p.end()
        self._tray.setIcon(QIcon(pix))
        self._tray.setToolTip("番茄钟")

        menu = QMenu()
        menu.setStyleSheet("""
            QMenu {
                background-color: #FFFFFF;
                border: 1px solid #E8D8D4;
                border-radius: 10px;
                padding: 6px;
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 6px;
                color: #5A4040;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: """ + BG_PINK + """;
                color: """ + TOMATO_RED + """;
            }
        """)
        show_action = QAction("显示窗口", self)
        show_action.triggered.connect(self.showNormal)
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self._quit)
        menu.addAction(show_action)
        menu.addAction(quit_action)
        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_tray_activated)
        self._tray.show()

    def _on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self.showNormal()

    def _on_title_click(self):
        """点击标题选择（占位，可后续扩展）"""
        pass

    # ───────────── 样式 ─────────────

    def _apply_style(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: """ + BG_PINK + """;
            }
            QWidget#centralWidget {
                background-color: """ + BG_PINK + """;
            }

            /* 标题选择按钮 */
            QPushButton#btnTitle {
                background-color: #FFFFFF;
                color: #8A7070;
                border: 1px solid #EDE0DC;
                border-radius: 22px;
                font-size: 14px;
                font-weight: 500;
                padding: 0 20px;
            }
            QPushButton#btnTitle:hover {
                background-color: #FFF8F6;
                border-color: """ + TOMATO_LIGHT + """;
            }
            QPushButton#btnTitle:pressed {
                background-color: #FFF0ED;
            }

            /* 主按钮 */
            QPushButton#btnPrimary {
                background-color: """ + TOMATO_RED + """;
                color: white;
                border: none;
                border-radius: 26px;
                font-size: 18px;
                font-weight: 600;
            }
            QPushButton#btnPrimary:hover {
                background-color: #C45A4C;
            }
            QPushButton#btnPrimary:pressed {
                background-color: #B04E42;
            }

            /* 重置按钮 */
            QPushButton#btnReset {
                background-color: transparent;
                color: #C0A09A;
                border: 1px solid #E0D0CC;
                border-radius: 16px;
                font-size: 12px;
            }
            QPushButton#btnReset:hover {
                background-color: #FFFFFF;
                color: """ + TOMATO_RED + """;
            }
            QPushButton#btnReset:pressed {
                background-color: #FFF0ED;
            }
        """)

    # ───────────── 计时逻辑 ─────────────

    def _toggle_timer(self):
        if self._is_running:
            self._pause()
        else:
            self._start()

    def _start(self):
        self._is_running = True
        self._timer.start()
        self._btn_start.setText("暂停")
        self._status_label.setText(
            "专注中…" if self._is_work_mode else "休息中…"
        )

    def _pause(self):
        self._is_running = False
        self._timer.stop()
        self._btn_start.setText("继续")
        self._status_label.setText("已暂停")

    def _reset(self):
        self._is_running = False
        self._timer.stop()
        self._is_work_mode = True
        self._total_seconds = WORK_DURATION
        self._remaining_seconds = WORK_DURATION
        self._btn_start.setText("开始专注")
        self._update_display()
        self._status_label.setText("点击「开始专注」开启 25 分钟专注")
        self._mode_label.setText("🍅 专注模式")
        self._mode_label.setStyleSheet("color: " + TOMATO_RED + ";")

    def _on_tick(self):
        self._remaining_seconds -= 1
        self._update_display()

        if self._remaining_seconds <= 0:
            self._timer.stop()
            self._is_running = False
            self._on_timer_finished()

    def _on_timer_finished(self):
        if self._is_work_mode:
            self._notify("🍅 专注结束！", "休息一下吧～")
            self._is_work_mode = False
            self._total_seconds = SHORT_BREAK_DURATION
            self._remaining_seconds = SHORT_BREAK_DURATION
            self._btn_start.setText("开始休息")
            self._status_label.setText("专注完成，点击开始休息")
            self._mode_label.setText("☕ 休息模式")
            self._mode_label.setStyleSheet("color: #D4A88A;")
        else:
            self._notify("☕ 休息结束！", "开始新一轮专注")
            self._is_work_mode = True
            self._total_seconds = WORK_DURATION
            self._remaining_seconds = WORK_DURATION
            self._btn_start.setText("开始专注")
            self._status_label.setText("休息完成，点击开始专注")
            self._mode_label.setText(" 专注模式")
            self._mode_label.setStyleSheet("color: " + TOMATO_RED + ";")

        self._update_display()

    def _update_display(self):
        minutes = self._remaining_seconds // 60
        seconds = self._remaining_seconds % 60
        time_text = f"{minutes:02d}:{seconds:02d}"

        elapsed = self._total_seconds - self._remaining_seconds
        progress = elapsed / self._total_seconds if self._total_seconds > 0 else 0

        self._tomato.set_time_text(time_text)
        self._tomato.set_label_text("专注" if self._is_work_mode else "休息")
        self._tomato.set_progress(progress)

        mode = "专注" if self._is_work_mode else "休息"
        self.setWindowTitle(f"番茄钟 - {time_text} {mode}")

    # ───────────── 系统通知 ─────────────

    def _notify(self, title: str, message: str):
        if hasattr(self, '_tray') and self._tray.isVisible():
            self._tray.showMessage(title, message, QSystemTrayIcon.Information, 5000)

    # ───────────── 事件处理 ─────────────

    def closeEvent(self, event):
        """关闭窗口时最小化到托盘"""
        if hasattr(self, '_tray') and self._tray.isVisible():
            self.hide()
            self._tray.showMessage("番茄钟", "已最小化到系统托盘", QSystemTrayIcon.Information, 2000)
            event.ignore()
        else:
            event.accept()

    def _quit(self):
        if hasattr(self, '_tray'):
            self._tray.hide()
        from PyQt5.QtWidgets import QApplication
        QApplication.quit()
