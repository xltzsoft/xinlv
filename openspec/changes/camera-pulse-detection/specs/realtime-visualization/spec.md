## ADDED Requirements

### Requirement: 实时视频显示

系统 SHALL 通过 OpenCV 窗口实时显示摄像头画面。

#### Scenario: 正常显示

- **WHEN** 摄像头正常采集画面时
- **THEN** 系统 SHALL 在窗口中以原始分辨率显示实时视频
- **AND** 在检测到人脸时，SHALL 在画面上绘制 ROI 区域的边界框（半透明绿色覆盖）

#### Scenario: 显示面部关键点

- **WHEN** 成功检测到面部关键点时
- **THEN** 系统 SHALL 在 ROI 区域上绘制半透明绿色覆盖层
- **AND** 覆盖层透明度约 30%

### Requirement: 脉搏波形显示

系统 SHALL 在视频画面上叠加实时脉搏波形图。

#### Scenario: 有足够信号数据

- **WHEN** 信号缓冲区有 ≥ 3 秒的有效数据时
- **THEN** 系统 SHALL 在画面底部区域绘制最近 5 秒的脉搏波形
- **AND** 波形 SHALL 以绿色线条绘制，线宽 2 像素
- **AND** 波形区域背景 SHALL 为半透明黑色

#### Scenario: 信号不足

- **WHEN** 有效信号数据不足 3 秒时
- **THEN** 系统 SHALL 在波形区域显示 "正在采集信号..." 的提示文字

### Requirement: 心率数值显示

系统 SHALL 在视频画面上以大字体显示当前心率数值。

#### Scenario: 心率可靠

- **WHEN** 心率估计标记为"可靠"时
- **THEN** 系统 SHALL 在画面右上角显示心率数值，格式为 "❤ XX BPM"
- **AND** 数字颜色为绿色
- **AND** 字体大小足够从正常观看距离（50cm）清晰可读

#### Scenario: 心率不稳定

- **WHEN** 心率估计标记为"不稳定"时
- **THEN** 系统 SHALL 显示心率数值但颜色改为黄色
- **AND** 在数值下方显示 "信号不稳定" 提示

#### Scenario: 无心率数据

- **WHEN** 尚未产生心率估计时
- **THEN** 系统 SHALL 显示 "-- BPM"
- **AND** 在下方显示 "等待检测..." 提示

### Requirement: 退出控制

系统 SHALL 支持通过键盘退出应用。

#### Scenario: 按键退出

- **WHEN** 用户按下 'q' 键或 ESC 键时
- **THEN** 系统 SHALL 释放摄像头资源
- **AND** 关闭所有 OpenCV 窗口
- **AND** 程序 SHALL 正常退出
