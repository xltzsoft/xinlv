# 📷 Camera Pulse Detection (摄像头脉搏检测)

通过普通摄像头实时检测人脸，利用远程光电容积脉搏波（rPPG）技术无接触地测量心率。

## 原理

当心脏跳动时，面部皮肤的血液灌注量发生微弱的周期性变化，导致反射光的颜色产生对应的微变化。本程序通过摄像头捕捉这种变化，使用 **POS（Plane Orthogonal to Skin）** 算法提取脉搏信号，并通过 FFT 频谱分析估算心率。

**基于学术研究：**
- Verkruysse et al. (2008) — 远程光电容积脉搏波成像
- De Haan & Jeanne (2013) — 基于色度的鲁棒脉搏率检测
- Wang et al. (2017) — POS 算法

## 安装

### 环境要求
- Python 3.9+
- 摄像头（内置或 USB，建议 30fps 以上，720p 以上）

### 安装步骤

```bash
# 克隆项目
cd xinlv

# 安装依赖
pip install -r requirements.txt
```

## 使用

```bash
python main.py
```

### 操作说明
- 程序启动后会自动打开摄像头
- 请面向摄像头，保持头部基本静止
- 等待约 5 秒让信号稳定
- 屏幕右上角会显示实时心率（BPM）
- 屏幕底部会显示实时脉搏波形
- 按 `q` 或 `ESC` 退出

### 最佳使用条件
- 🔆 稳定的室内照明（避免荧光灯闪烁）
- 🧍 保持头部基本静止
- 📏 面部距摄像头 30-80cm
- 🚫 避免强烈阳光直射

## 项目结构

```
├── main.py                    # 入口程序
├── face_detector.py           # 人脸检测与 ROI 提取
├── rppg_processor.py          # POS 算法信号处理
├── heart_rate_estimator.py    # 心率估计（滤波 + FFT）
├── visualizer.py              # 实时可视化渲染
├── requirements.txt           # 依赖列表
└── README.md                  # 本文件
```

## 注意事项

⚠️ 本程序仅供学习和演示用途，**不是医疗器械**，不可用于医疗诊断。
