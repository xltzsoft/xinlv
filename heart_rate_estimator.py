"""
心率估计模块

对 rPPG 信号进行带通滤波和 FFT 频谱分析，估计心率（BPM）。
"""

import time
import numpy as np
from scipy.signal import butter, filtfilt


class HeartRateEstimator:
    """基于 FFT 频谱分析的心率估计器。"""

    def __init__(self, low_hz: float = 0.7, high_hz: float = 3.5,
                 min_signal_duration: float = 5.0,
                 update_interval: float = 1.0,
                 snr_threshold: float = 2.0):
        """
        初始化心率估计器。

        Args:
            low_hz: 带通滤波器下限频率 (Hz)，对应 42 BPM
            high_hz: 带通滤波器上限频率 (Hz)，对应 210 BPM
            min_signal_duration: 最小信号时长要求（秒）
            update_interval: 心率更新间隔（秒）
            snr_threshold: 信号质量判定阈值（主峰/次峰功率比）
        """
        self.low_hz = low_hz
        self.high_hz = high_hz
        self.min_signal_duration = min_signal_duration
        self.update_interval = update_interval
        self.snr_threshold = snr_threshold

        # 当前心率状态
        self.current_bpm: int | None = None
        self.is_reliable: bool = False
        self.filtered_signal: np.ndarray = np.array([])

        # 更新计时
        self._last_update_time = 0.0

    def estimate(self, pulse_signal: np.ndarray,
                 fps: float) -> tuple[int | None, bool]:
        """
        从脉搏信号估计心率。

        Args:
            pulse_signal: POS 算法输出的脉搏信号
            fps: 信号采样率

        Returns:
            (bpm, is_reliable):
                bpm: 心率值（整数），数据不足时为 None
                is_reliable: True 表示信号可靠
        """
        # 检查更新间隔
        current_time = time.time()
        if current_time - self._last_update_time < self.update_interval:
            return self.current_bpm, self.is_reliable

        self._last_update_time = current_time

        # 检查信号长度
        if len(pulse_signal) == 0:
            return None, False

        signal_duration = len(pulse_signal) / fps
        if signal_duration < self.min_signal_duration:
            return None, False

        # 带通滤波
        filtered = self._bandpass_filter(pulse_signal, fps)
        if filtered is None or len(filtered) == 0:
            return None, False

        self.filtered_signal = filtered

        # FFT 频谱分析
        bpm, is_reliable = self._fft_heart_rate(filtered, fps)

        self.current_bpm = bpm
        self.is_reliable = is_reliable

        return bpm, is_reliable

    def _bandpass_filter(self, signal: np.ndarray,
                         fps: float) -> np.ndarray | None:
        """
        4 阶 Butterworth 带通滤波器。

        Args:
            signal: 输入信号
            fps: 采样率

        Returns:
            滤波后的信号，失败返回 None
        """
        nyquist = fps / 2.0

        # 确保截止频率在有效范围内
        if self.low_hz >= nyquist or self.high_hz >= nyquist:
            # 帧率太低，调整截止频率
            high = min(self.high_hz, nyquist * 0.9)
            low = min(self.low_hz, high * 0.5)
        else:
            low = self.low_hz
            high = self.high_hz

        if low >= high or low <= 0:
            return None

        try:
            b, a = butter(4, [low / nyquist, high / nyquist], btype='band')
            filtered = filtfilt(b, a, signal)
            return filtered
        except (ValueError, np.linalg.LinAlgError):
            return None

    def _fft_heart_rate(self, signal: np.ndarray,
                        fps: float) -> tuple[int | None, bool]:
        """
        FFT 频谱分析估计心率。

        Args:
            signal: 带通滤波后的信号
            fps: 采样率

        Returns:
            (bpm, is_reliable)
        """
        n = len(signal)
        if n < 2:
            return None, False

        # 加窗减少频谱泄漏
        window = np.hanning(n)
        windowed_signal = signal * window

        # FFT
        fft_result = np.fft.rfft(windowed_signal)
        freqs = np.fft.rfftfreq(n, d=1.0 / fps)
        power = np.abs(fft_result) ** 2

        # 仅在感兴趣的频率范围内搜索
        valid_mask = (freqs >= self.low_hz) & (freqs <= self.high_hz)
        valid_freqs = freqs[valid_mask]
        valid_power = power[valid_mask]

        if len(valid_power) == 0:
            return None, False

        # 找到功率最大的峰值
        peak_idx = np.argmax(valid_power)
        peak_freq = valid_freqs[peak_idx]
        peak_power = valid_power[peak_idx]

        # BPM = 频率(Hz) * 60
        bpm = int(round(peak_freq * 60))

        # 信号质量评估：主峰与次峰的功率比
        is_reliable = False
        if len(valid_power) > 1:
            sorted_power = np.sort(valid_power)[::-1]
            if sorted_power[1] > 0:
                snr = sorted_power[0] / sorted_power[1]
                is_reliable = snr >= self.snr_threshold
            else:
                is_reliable = True  # 只有一个峰，认为可靠

        # 合理性检查
        if bpm < 40 or bpm > 220:
            return None, False

        return bpm, is_reliable
