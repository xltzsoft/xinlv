## Context

本项目从零构建一个基于摄像头的远程脉搏检测桌面应用。核心原理是远程光电容积脉搏波（rPPG）——当心脏跳动时，面部皮肤的血液灌注量发生微弱的周期性变化，导致反射光的颜色（主要是绿色通道）产生对应的微变化。通过摄像头捕捉这种变化，经过信号处理后可以提取出脉搏信号并估算心率。

当前工作区（`d:\xinlv`）是一个全新的空项目，无已有代码约束。

**关键学术基础：**
- Verkruysse et al. (2008) — 证明普通摄像头可采集 rPPG 信号
- De Haan & Jeanne (2013) — CHROM 色度算法
- Wang et al. (2017) — POS (Plane Orthogonal to Skin) 算法，当前 SOTA 传统方法

## Goals / Non-Goals

**Goals:**
- 实时从摄像头画面中检测人脸并提取脉搏信号
- 准确估计心率（BPM），误差目标 ±5 BPM（静坐条件下）
- 提供直观的实时可视化界面（视频 + 波形 + BPM 数值）
- 开箱即用：无需 GPU，普通笔记本电脑即可运行
- 代码模块化清晰，便于后续扩展

**Non-Goals:**
- 不追求医疗级精度（非医疗器械）
- 不支持多人同时检测（仅单人）
- 不实现血氧（SpO2）检测（需要特殊光源或多波长分析）
- 不构建 Web 界面或移动端应用（桌面端 OpenCV 窗口即可）
- 不集成深度学习模型（使用传统算法 POS，避免依赖 PyTorch/TensorFlow）

## Decisions

### Decision 1: 使用 POS 算法而非 CHROM 或深度学习方法

**选择**: POS (Plane Orthogonal to Skin)
**替代方案**:
- CHROM：性能略低于 POS，在运动场景下表现较差
- 深度学习（MTTS-CAN, PhysNet）：精度更高但需要 GPU 和预训练模型，部署复杂度高
- Green Channel：最简单但抗干扰能力最差

**理由**: POS 是当前最优的传统算法，在 Wang et al. (2017) 中被证明优于 CHROM 和 ICA 方法。无需训练数据或 GPU，适合轻量级桌面应用。核心公式简洁（仅需 RGB 通道线性组合），实现和调试成本低。

### Decision 2: 使用 MediaPipe Face Mesh 进行面部检测

**选择**: MediaPipe Face Mesh (468 landmarks)
**替代方案**:
- OpenCV Haar Cascade：速度快但精度低，无法精确定位脸颊/前额区域
- dlib 68 landmarks：精度好但安装复杂（需编译），性能低于 MediaPipe
- MTCNN/RetinaFace：DL-based，过于重量级

**理由**: MediaPipe 提供 468 个面部关键点，可以精确定义前额和左右脸颊的 ROI 区域，且通过 `pip install mediapipe` 即可安装，CPU 推理速度 > 30fps。

### Decision 3: ROI 策略 — 前额 + 双颊三区域融合

**选择**: 从 468 landmarks 中选取前额区域（landmarks 10, 338, 297, 67）和左右脸颊区域（landmarks 50, 101, 118, 330, 329, 347），取三个区域 RGB 均值后平均。

**理由**: 前额和脸颊皮肤较薄、血管密集，rPPG 信号强度最高。多区域融合可降低局部噪声影响，提高信号质量。

### Decision 4: 信号处理流水线

```
RGB均值提取 → POS算法 → 带通滤波(0.7-3.5Hz) → FFT频谱分析 → 峰值检测 → BPM
```

- **滑动窗口**: 使用 10 秒的信号缓冲区（约 300 帧 @30fps），每秒更新一次心率估计
- **带通滤波**: Butterworth 4阶，通带 0.7-3.5 Hz（42-210 BPM）
- **心率估计**: 对滤波后的信号做 FFT，取功率谱密度最大峰值对应的频率，乘以 60 即为 BPM
- **信号质量**: 通过峰值与次峰值的比值（SNR）判断信号是否可靠

### Decision 5: 项目结构

```
d:\xinlv\
├── main.py                    # 入口，初始化摄像头和主循环
├── face_detector.py           # MediaPipe 面部检测与 ROI 提取
├── rppg_processor.py          # POS 算法核心实现
├── heart_rate_estimator.py    # 带通滤波、FFT、BPM 估计
├── visualizer.py              # OpenCV 实时可视化渲染
├── requirements.txt           # 依赖列表
└── README.md                  # 使用说明
```

## Risks / Trade-offs

- **光照敏感** → 在稳定的室内照明下使用，避免闪烁的荧光灯或强烈的阳光直射。可在README中说明最佳使用条件。
- **运动伪影** → POS 算法有一定抗运动能力，但用户大幅头部移动仍会影响精度。建议用户保持头部基本静止。
- **肤色差异** → 深肤色用户的 rPPG 信号幅度较弱，可能影响准确性。多区域 ROI 融合可部分缓解。
- **摄像头质量** → 低质量摄像头（低帧率、高压缩）会降低信号质量。建议至少 30fps、720p。
- **前额遮挡** → 刘海遮挡前额时，该 ROI 失效。可依赖脸颊区域作为后备。
