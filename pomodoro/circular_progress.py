"""番茄造型进度组件"""

import math
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QRectF, QPointF
from PyQt5.QtGui import (
    QPainter, QColor, QFont, QPen, QPainterPath,
    QRadialGradient, QLinearGradient
)


class TomatoTimer(QWidget):
    """番茄造型计时器：番茄圆形主体 + 绿色叶柄 + 刻度 + 倒计时 + 播放图标"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._progress = 0.0  # 0.0 ~ 1.0
        self._time_text = "25:00"
        self._label_text = "专注"
        self.setFixedSize(280, 310)

    def set_progress(self, value: float):
        self._progress = max(0.0, min(1.0, value))
        self.update()

    def set_time_text(self, text: str):
        self._time_text = text
        self.update()

    def set_label_text(self, text: str):
        self._label_text = text
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()

        # ── 番茄主体参数 ──
        tomato_radius = min(w, h) // 2 - 12
        cx = w / 2
        cy = h / 2 + 8  # 略偏下，给叶柄留空间
        tomato_color = QColor("#D4695A")

        # ─ 番茄阴影（柔和投影） ──
        shadow_color = QColor("#D4695A")
        shadow_color.setAlpha(35)
        painter.setPen(Qt.NoPen)
        painter.setBrush(shadow_color)
        painter.drawEllipse(
            QRectF(cx - tomato_radius - 6, cy - tomato_radius - 2,
                   (tomato_radius + 6) * 2, (tomato_radius + 6) * 2)
        )

        # ─ 番茄主体（径向渐变，带立体感） ──
        tomato_gradient = QRadialGradient(
            cx - tomato_radius * 0.25, cy - tomato_radius * 0.3,
            tomato_radius * 1.4
        )
        tomato_gradient.setColorAt(0, QColor("#E07B6C"))
        tomato_gradient.setColorAt(0.7, QColor("#D4695A"))
        tomato_gradient.setColorAt(1, QColor("#C45A4C"))
        painter.setBrush(tomato_gradient)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            QRectF(cx - tomato_radius, cy - tomato_radius,
                   tomato_radius * 2, tomato_radius * 2)
        )

        # ── 进度环（番茄外圈细线） ──
        ring_radius = tomato_radius + 3
        track_color = QColor("#E8A89E")
        track_color.setAlpha(80)
        track_pen = QPen(track_color, 3)
        track_pen.setCapStyle(Qt.RoundCap)
        painter.setPen(track_pen)
        ring_rect = QRectF(
            cx - ring_radius, cy - ring_radius,
            ring_radius * 2, ring_radius * 2
        )
        painter.drawArc(ring_rect, 90 * 16, -360 * 16)

        if self._progress > 0:
            arc_color = QColor("#D4695A") if self._label_text == "专注" else QColor("#E8A89E")
            arc_pen = QPen(arc_color, 3)
            arc_pen.setCapStyle(Qt.RoundCap)
            painter.setPen(arc_pen)
            angle = int(360 * self._progress * 16)
            painter.drawArc(ring_rect, 90 * 16, -angle)

        # ── 番茄叶柄（绿色叶子） ──
        self._draw_stem(painter, cx, cy - tomato_radius)

        # ── 刻度线（底部弧形排列） ──
        self._draw_ticks(painter, cx, cy, tomato_radius)

        # ── 倒计时文字（白色大号） ─
        time_font = QFont("Helvetica Neue", 52, QFont.Bold)
        painter.setFont(time_font)
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(
            QRectF(0, cy - 30, w, 70),
            Qt.AlignCenter, self._time_text
        )

        # ── 播放/暂停图标 ──
        if self._progress == 0:
            self._draw_play_icon(painter, cx, cy + 60)
        else:
            self._draw_pause_icon(painter, cx, cy + 60)

        painter.end()

    def _draw_stem(self, painter, cx, top_y):
        """绘制绿色番茄叶柄"""
        stem_color = QColor("#7ECB6E")
        stem_dark  = QColor("#5FB84E")
        painter.setPen(Qt.NoPen)

        # 中心叶片（竖直椭圆）
        painter.setBrush(stem_color)
        painter.drawEllipse(
            QRectF(cx - 8, top_y - 32, 16, 34)
        )

        # 左侧叶片（斜向）
        painter.save()
        painter.translate(cx - 6, top_y - 14)
        painter.rotate(-40)
        painter.setBrush(stem_color)
        painter.drawEllipse(QRectF(-8, -18, 16, 28))
        painter.restore()

        # 右侧叶片（斜向）
        painter.save()
        painter.translate(cx + 6, top_y - 14)
        painter.rotate(40)
        painter.setBrush(stem_color)
        painter.drawEllipse(QRectF(-8, -18, 16, 28))
        painter.restore()

        # 更左侧小叶片
        painter.save()
        painter.translate(cx - 14, top_y - 8)
        painter.rotate(-60)
        painter.setBrush(stem_dark)
        painter.drawEllipse(QRectF(-6, -14, 12, 22))
        painter.restore()

        # 更右侧小叶片
        painter.save()
        painter.translate(cx + 14, top_y - 8)
        painter.rotate(60)
        painter.setBrush(stem_dark)
        painter.drawEllipse(QRectF(-6, -14, 12, 22))
        painter.restore()

        # 茎（短粗连接）
        painter.setBrush(stem_dark)
        painter.drawEllipse(
            QRectF(cx - 5, top_y - 4, 10, 12)
        )

    def _draw_ticks(self, painter, cx, cy, radius):
        """绘制底部弧形刻度线"""
        tick_color = QColor("#E8A89E")
        tick_color.setAlpha(180)
        painter.setPen(QPen(tick_color, 2.5))
        painter.setPen(Qt.NoPen)

        # 刻度范围：从底部左侧到右侧，约180度弧
        num_ticks = 24
        arc_start = -30   # 左侧起始角度（相对于正上方12点方向）
        arc_end   = 30    # 右侧结束角度

        tick_radius = radius * 0.78
        tick_length = 14

        for i in range(num_ticks):
            t = i / (num_ticks - 1)
            angle_deg = arc_start + t * (arc_end - arc_start)
            angle_rad = math.radians(angle_deg - 90)  # 转换为数学角度

            x1 = cx + tick_radius * math.cos(angle_rad)
            y1 = cy + tick_radius * math.sin(angle_rad)

            # 进度内刻度更亮
            progress_threshold = self._progress
            tick_t = i / (num_ticks - 1)
            if tick_t <= progress_threshold:
                p = painter
                white_tick = QColor("#FFFFFF")
                white_tick.setAlpha(200)
                p.setPen(QPen(white_tick, 3))
                p.drawLine(
                    QPointF(x1, y1 - tick_length / 2),
                    QPointF(x1, y1 + tick_length / 2)
                )
            else:
                painter.setPen(QPen(tick_color, 2.5))
                painter.drawLine(
                    QPointF(x1, y1 - tick_length / 2),
                    QPointF(x1, y1 + tick_length / 2)
                )

    def _draw_play_icon(self, painter, cx, cy):
        """绘制播放图标（白色三角+竖线）"""
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#FFFFFF"))

        # 三角形
        tri_path = QPainterPath()
        tri_path.moveTo(cx - 8, cy - 12)
        tri_path.lineTo(cx - 8, cy + 12)
        tri_path.lineTo(cx + 10, cy)
        tri_path.closeSubpath()
        painter.drawPath(tri_path)

        # 竖线
        painter.drawRect(QRectF(cx + 14, cy - 12, 3, 24))

    def _draw_pause_icon(self, painter, cx, cy):
        """绘制暂停图标"""
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawRect(QRectF(cx - 12, cy - 12, 6, 24))
        painter.drawRect(QRectF(cx + 6, cy - 12, 6, 24))
