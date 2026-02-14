"""
实时可视化模块

在 OpenCV 窗口上渲染 ROI 覆盖层、脉搏波形图和心率数值显示。
"""

import cv2
import numpy as np


class Visualizer:
    """OpenCV 实时可视化渲染器。"""

    # 颜色定义 (BGR)
    COLOR_GREEN = (0, 255, 0)
    COLOR_YELLOW = (0, 255, 255)
    COLOR_WHITE = (255, 255, 255)
    COLOR_RED = (0, 0, 255)
    COLOR_DARK_GREEN = (0, 180, 0)

    # 波形区域配置
    WAVEFORM_HEIGHT = 120
    WAVEFORM_MARGIN = 10

    def __init__(self):
        """初始化可视化器。"""
        self.window_name = "Camera Pulse Detection"

    def draw(self, frame: np.ndarray, roi_polygons: list,
             pulse_signal: np.ndarray, bpm: int | None,
             is_reliable: bool, buffer_duration: float) -> np.ndarray:
        """
        在画面上绘制所有 UI 元素。

        Args:
            frame: BGR 格式的原始画面
            roi_polygons: ROI 多边形列表
            pulse_signal: 脉搏信号（用于波形绘制）
            bpm: 当前心率，None 表示尚无数据
            is_reliable: 心率是否可靠
            buffer_duration: 当前缓冲区数据时长（秒）

        Returns:
            绘制完成后的画面
        """
        display = frame.copy()

        # 1. 绘制 ROI 覆盖层
        self._draw_roi_overlay(display, roi_polygons)

        # 2. 绘制脉搏波形
        self._draw_waveform(display, pulse_signal, buffer_duration)

        # 3. 绘制心率数值
        self._draw_heart_rate(display, bpm, is_reliable)

        # 4. 绘制状态提示
        self._draw_status(display, bpm, buffer_duration, roi_polygons)

        return display

    def _draw_roi_overlay(self, frame: np.ndarray, roi_polygons: list):
        """
        在 ROI 区域上绘制半透明绿色覆盖层（透明度 ~30%）。
        """
        if not roi_polygons:
            return

        overlay = frame.copy()
        for polygon in roi_polygons:
            cv2.fillPoly(overlay, [polygon], self.COLOR_GREEN)

        # 30% 透明度混合
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)

        # 绘制边框
        for polygon in roi_polygons:
            cv2.polylines(frame, [polygon], True, self.COLOR_GREEN, 1)

    def _draw_waveform(self, frame: np.ndarray, pulse_signal: np.ndarray,
                       buffer_duration: float):
        """
        在画面底部绘制脉搏波形（绿色线条，半透明黑色背景）。
        """
        h, w = frame.shape[:2]
        wf_h = self.WAVEFORM_HEIGHT
        margin = self.WAVEFORM_MARGIN

        # 波形区域位置（底部）
        y_start = h - wf_h - margin
        y_end = h - margin
        x_start = margin
        x_end = w - margin

        # 绘制半透明黑色背景
        overlay = frame.copy()
        cv2.rectangle(overlay, (x_start, y_start), (x_end, y_end),
                      (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        # 绘制边框
        cv2.rectangle(frame, (x_start, y_start), (x_end, y_end),
                      self.COLOR_DARK_GREEN, 1)

        # 检查信号长度
        if len(pulse_signal) < 30 or buffer_duration < 3.0:
            # 信号不足，显示提示文字
            text = "Collecting signal..."
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX,
                                        0.6, 1)[0]
            text_x = x_start + (x_end - x_start - text_size[0]) // 2
            text_y = y_start + (wf_h + text_size[1]) // 2
            cv2.putText(frame, text, (text_x, text_y),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                        self.COLOR_GREEN, 1, cv2.LINE_AA)
            return

        # 取最近 5 秒的波形数据（或所有可用数据）
        display_samples = min(len(pulse_signal), 150)  # ~5s @ 30fps
        waveform = pulse_signal[-display_samples:]

        # 归一化信号到绘制区域高度
        if np.ptp(waveform) > 1e-10:
            normalized = (waveform - np.min(waveform)) / np.ptp(waveform)
        else:
            normalized = np.full_like(waveform, 0.5)

        # 计算像素坐标
        draw_width = x_end - x_start - 20
        draw_height = wf_h - 20

        points = []
        for i, val in enumerate(normalized):
            px = x_start + 10 + int(i * draw_width / (len(normalized) - 1))
            py = y_end - 10 - int(val * draw_height)
            points.append((px, py))

        # 绘制波形线条
        if len(points) >= 2:
            pts = np.array(points, dtype=np.int32).reshape((-1, 1, 2))
            cv2.polylines(frame, [pts], False, self.COLOR_GREEN, 2,
                          cv2.LINE_AA)

    def _draw_heart_rate(self, frame: np.ndarray, bpm: int | None,
                         is_reliable: bool):
        """
        在右上角显示心率数值。
        """
        h, w = frame.shape[:2]

        # 背景区域
        bg_x1 = w - 220
        bg_y1 = 10
        bg_x2 = w - 10
        bg_y2 = 90

        # 半透明黑色背景
        overlay = frame.copy()
        cv2.rectangle(overlay, (bg_x1, bg_y1), (bg_x2, bg_y2),
                      (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

        if bpm is not None:
            # 选择颜色
            color = self.COLOR_GREEN if is_reliable else self.COLOR_YELLOW

            # 心形符号 + BPM 数值
            bpm_text = f"{bpm} BPM"
            cv2.putText(frame, bpm_text, (bg_x1 + 15, bg_y1 + 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3,
                        cv2.LINE_AA)

            # 不稳定提示
            if not is_reliable:
                cv2.putText(frame, "Signal unstable",
                            (bg_x1 + 15, bg_y1 + 75),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                            self.COLOR_YELLOW, 1, cv2.LINE_AA)
        else:
            # 无数据
            cv2.putText(frame, "-- BPM", (bg_x1 + 15, bg_y1 + 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 1.2,
                        self.COLOR_WHITE, 3, cv2.LINE_AA)
            cv2.putText(frame, "Waiting...", (bg_x1 + 15, bg_y1 + 75),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                        self.COLOR_WHITE, 1, cv2.LINE_AA)

    def _draw_status(self, frame: np.ndarray, bpm: int | None,
                     buffer_duration: float, roi_polygons: list):
        """
        在左上角绘制状态信息。
        """
        h, w = frame.shape[:2]

        # 状态文字
        if not roi_polygons:
            status = "No face detected"
            color = self.COLOR_YELLOW
        elif buffer_duration < 5.0:
            remaining = int(5.0 - buffer_duration)
            status = f"Stabilizing... {remaining}s"
            color = self.COLOR_YELLOW
        elif bpm is None:
            status = "Processing signal..."
            color = self.COLOR_YELLOW
        else:
            status = "Measuring"
            color = self.COLOR_GREEN

        # 半透明背景
        overlay = frame.copy()
        cv2.rectangle(overlay, (10, 10), (250, 45), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

        # 状态指示灯
        cv2.circle(frame, (25, 28), 6, color, -1)
        cv2.putText(frame, status, (40, 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 1, cv2.LINE_AA)

        # FPS 显示
        cv2.putText(frame, "Press 'q' to quit", (10, h - self.WAVEFORM_HEIGHT - 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4,
                    (150, 150, 150), 1, cv2.LINE_AA)

    def show(self, frame: np.ndarray) -> int:
        """
        显示画面并等待按键。

        Returns:
            按键的 ASCII 值
        """
        cv2.imshow(self.window_name, frame)
        return cv2.waitKey(1) & 0xFF

    def close(self):
        """关闭所有 OpenCV 窗口。"""
        cv2.destroyAllWindows()
