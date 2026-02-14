"""
Camera Pulse Detection — 摄像头脉搏检测

通过摄像头画面拍摄面部，利用 rPPG 技术无接触地实时测量心率。

Usage:
    python main.py
"""

import sys
import numpy as np
import cv2

from face_detector import FaceDetector
from rppg_processor import RPPGProcessor
from heart_rate_estimator import HeartRateEstimator
from visualizer import Visualizer


def main():
    """主程序入口。"""
    print("=" * 50)
    print("  Camera Pulse Detection")
    print("  摄像头脉搏检测")
    print("=" * 50)
    print()
    print("正在打开摄像头...")

    # 初始化摄像头
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("[错误] 无法打开摄像头！请检查：")
        print("  1. 摄像头是否已连接")
        print("  2. 摄像头是否被其他程序占用")
        print("  3. 摄像头驱动是否正常")
        sys.exit(1)

    # 设置摄像头参数
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)

    # 获取实际参数
    actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    actual_fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"摄像头已打开: {actual_width}x{actual_height} @ {actual_fps:.0f}fps")
    print()
    print("请面向摄像头，保持头部基本静止")
    print("按 'q' 或 ESC 退出")
    print()

    # 初始化各模块
    face_detector = FaceDetector()
    rppg_processor = RPPGProcessor(buffer_duration=10.0, fps=actual_fps)
    hr_estimator = HeartRateEstimator()
    visualizer = Visualizer()

    try:
        while True:
            # 1. 读取一帧
            ret, frame = cap.read()
            if not ret:
                print("[警告] 无法读取摄像头画面")
                break

            # 镜像翻转，更自然
            frame = cv2.flip(frame, 1)

            # 2. 人脸检测
            landmarks = face_detector.detect(frame)

            # 3. ROI 提取与信号处理
            roi_polygons = []
            bpm = hr_estimator.current_bpm
            is_reliable = hr_estimator.is_reliable
            pulse_signal = rppg_processor.pulse_signal

            if landmarks is not None:
                rgb_mean, roi_polygons = face_detector.extract_roi(
                    frame, landmarks
                )

                if rgb_mean is not None:
                    # 4. 更新 rPPG 信号
                    pulse_signal = rppg_processor.update(rgb_mean)

                    # 5. 心率估计
                    if len(pulse_signal) > 0:
                        bpm, is_reliable = hr_estimator.estimate(
                            pulse_signal, rppg_processor.fps
                        )
            else:
                # 人脸丢失，检查是否需要重置缓冲区
                rppg_processor.check_face_lost()

            # 6. 可视化渲染
            display = visualizer.draw(
                frame=frame,
                roi_polygons=roi_polygons,
                pulse_signal=pulse_signal,
                bpm=bpm,
                is_reliable=is_reliable,
                buffer_duration=rppg_processor.get_buffer_duration(),
            )

            # 7. 显示画面并检查退出
            key = visualizer.show(display)
            if key == ord('q') or key == 27:  # 'q' 或 ESC
                print("\n正在退出...")
                break

    except KeyboardInterrupt:
        print("\n检测到 Ctrl+C，正在退出...")

    finally:
        # 释放资源
        cap.release()
        face_detector.close()
        visualizer.close()
        print("资源已释放，程序结束。")


if __name__ == "__main__":
    main()
