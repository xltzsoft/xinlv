## Why

通过普通摄像头（webcam）实时检测人脸区域的微弱颜色变化，提取远程光电容积脉搏波（rPPG）信号，无接触地测量心率（BPM）。该技术基于成熟的学术研究（Verkruysse 2008, De Haan 2013），利用血液循环引起的皮肤颜色微变化来反演脉搏信号。项目目标是构建一个开箱即用的桌面应用，实时显示脉搏波形和心率数值。

## What Changes

- 新建完整的 Python 项目，包含实时摄像头采集、人脸检测、ROI 提取、rPPG 信号处理和心率估计全链路
- 使用 MediaPipe Face Mesh 进行精确的面部关键点定位，提取前额和脸颊 ROI
- 实现 POS（Plane Orthogonal to Skin）算法从 RGB 通道提取脉搏信号
- 实时带通滤波（0.7-3.5 Hz，对应 42-210 BPM）和频谱分析估计心率
- 使用 OpenCV 渲染实时视频画面，叠加脉搏波形图和心率数值显示
- 支持信号质量评估，在信号不稳定时给出提示

## Capabilities

### New Capabilities
- `face-detection`: 摄像头采集与 MediaPipe 面部关键点检测，提取前额/脸颊 ROI 区域
- `rppg-signal-extraction`: 基于 POS 算法的远程光电容积脉搏波信号提取
- `heart-rate-estimation`: 带通滤波 + FFT 频谱分析估计实时心率（BPM）
- `realtime-visualization`: OpenCV 实时视频叠加脉搏波形和心率数据显示

### Modified Capabilities
<!-- 无现有 capability 需要修改 -->

## Impact

- **新增文件**: `main.py`（入口）、`face_detector.py`（人脸检测）、`rppg_processor.py`（信号处理）、`heart_rate_estimator.py`（心率估计）、`visualizer.py`（可视化）
- **依赖库**: `opencv-python`, `mediapipe`, `numpy`, `scipy`
- **硬件要求**: 普通 USB/内置摄像头，无需特殊硬件
- **运行环境**: Python 3.9+，Windows/macOS/Linux
