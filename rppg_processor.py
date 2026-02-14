"""
rPPG 信号提取模块

实现 POS（Plane Orthogonal to Skin）算法，
从 RGB 通道时间序列中提取脉搏波信号。

参考论文：
    Wang, W., den Brinker, A. C., Stuijk, S., & de Haan, G. (2017).
    "Algorithmic Principles of Remote PPG."
    IEEE Transactions on Biomedical Engineering, 64(7), 1479-1491.
"""

import time
import numpy as np
from collections import deque


class RPPGProcessor:
    """基于 POS 算法的 rPPG 信号处理器。"""

    def __init__(self, buffer_duration: float = 10.0, fps: float = 30.0):
        """
        初始化信号处理器。

        Args:
            buffer_duration: 信号缓冲区时长（秒），默认 10 秒
            fps: 预估帧率，用于计算缓冲区大小
        """
        self.buffer_duration = buffer_duration
        self.fps = fps
        self.buffer_size = int(buffer_duration * fps)

        # RGB 时间序列缓冲区
        self.rgb_buffer = deque(maxlen=self.buffer_size)
        # 时间戳缓冲区，用于精确计算实际帧率
        self.time_buffer = deque(maxlen=self.buffer_size)

        # POS 算法输出的脉搏信号
        self.pulse_signal = np.array([])

        # 人脸丢失计时
        self._last_face_time = time.time()
        self._face_lost_threshold = 1.0  # 人脸丢失超过 1 秒则重置

    def update(self, rgb_mean: np.ndarray) -> np.ndarray:
        """
        添加新的 RGB 均值数据到缓冲区并处理。

        Args:
            rgb_mean: [R, G, B] 三个通道的均值

        Returns:
            处理后的脉搏信号数组（可能为空）
        """
        current_time = time.time()
        self._last_face_time = current_time

        self.rgb_buffer.append(rgb_mean.copy())
        self.time_buffer.append(current_time)

        # 更新实际帧率
        if len(self.time_buffer) > 1:
            time_span = self.time_buffer[-1] - self.time_buffer[0]
            if time_span > 0:
                self.fps = (len(self.time_buffer) - 1) / time_span

        # 至少需要 2 秒数据才能处理
        min_frames = int(2.0 * self.fps)
        if len(self.rgb_buffer) < max(min_frames, 30):
            self.pulse_signal = np.array([])
            return self.pulse_signal

        # 运行 POS 算法
        self.pulse_signal = self._pos_algorithm()
        return self.pulse_signal

    def check_face_lost(self) -> bool:
        """
        检查人脸是否丢失过久，如果是则重置缓冲区。

        Returns:
            True 如果缓冲区被重置
        """
        elapsed = time.time() - self._last_face_time
        if elapsed > self._face_lost_threshold and len(self.rgb_buffer) > 0:
            self.reset()
            return True
        return False

    def reset(self):
        """清空缓冲区，重新开始信号积累。"""
        self.rgb_buffer.clear()
        self.time_buffer.clear()
        self.pulse_signal = np.array([])

    def get_buffer_duration(self) -> float:
        """获取当前缓冲区中数据的时间跨度（秒）。"""
        if len(self.time_buffer) < 2:
            return 0.0
        return self.time_buffer[-1] - self.time_buffer[0]

    def _pos_algorithm(self) -> np.ndarray:
        """
        POS (Plane Orthogonal to Skin) 算法核心实现。

        算法步骤：
        1. 对 RGB 时间序列进行时域归一化（除以滑动窗口均值）
        2. 计算两个投影信号：
           S1 = G_n - B_n (近似)
           S2 = G_n + B_n - 2*R_n (近似)
           其中 X_n = X / mean(X) 为归一化后的通道值
        3. 通过标准差比值 α = σ(S1)/σ(S2) 加权合成：
           H = S1 + α * S2

        Returns:
            脉搏信号数组
        """
        rgb = np.array(self.rgb_buffer)  # shape: (N, 3), columns: R, G, B
        n = len(rgb)

        # 使用滑动窗口进行 POS 计算
        # 窗口大小约 1.6 秒（Wang et al. 推荐）
        window_size = int(1.6 * self.fps)
        window_size = max(window_size, 32)

        # 输出信号
        h_signal = np.zeros(n)

        for t in range(window_size, n):
            # 取当前窗口
            start = t - window_size
            window = rgb[start:t, :]  # (window_size, 3)

            # 时域归一化：每个通道除以该窗口的均值
            mean_rgb = np.mean(window, axis=0)

            # 避免除零
            if np.any(mean_rgb < 1e-6):
                continue

            # 归一化
            normalized = window / mean_rgb  # (window_size, 3)

            # R_n, G_n, B_n
            r_n = normalized[:, 0]
            g_n = normalized[:, 1]
            b_n = normalized[:, 2]

            # POS 投影
            # S1 = G_n - B_n
            s1 = g_n - b_n
            # S2 = G_n + B_n - 2 * R_n
            s2 = g_n + b_n - 2.0 * r_n

            # 计算 alpha
            std_s1 = np.std(s1)
            std_s2 = np.std(s2)

            if std_s2 < 1e-10:
                alpha = 0.0
            else:
                alpha = std_s1 / std_s2

            # 合成信号
            h = s1 + alpha * s2

            # 只取窗口最后一个值作为当前时刻的输出
            h_signal[t] = h[-1]

        # 截取有效部分（去掉前面填充的零）
        valid_start = window_size
        if valid_start < n:
            pulse = h_signal[valid_start:]
        else:
            pulse = np.array([])

        return pulse
