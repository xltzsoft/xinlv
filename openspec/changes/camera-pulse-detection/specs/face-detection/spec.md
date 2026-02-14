## ADDED Requirements

### Requirement: 摄像头画面采集

系统 SHALL 通过 OpenCV 打开默认摄像头设备，以不低于 30fps 的帧率采集视频画面。

#### Scenario: 成功打开摄像头

- **WHEN** 程序启动时
- **THEN** 系统 SHALL 打开设备编号为 0 的摄像头
- **AND** 以循环方式持续读取画面帧

#### Scenario: 摄像头不可用

- **WHEN** 无法打开摄像头设备时
- **THEN** 系统 SHALL 输出错误信息提示用户检查摄像头连接
- **AND** 程序 SHALL 安全退出

### Requirement: 面部关键点检测

系统 SHALL 使用 MediaPipe Face Mesh 对每一帧画面进行精确的面部关键点检测（468 个 landmarks）。

#### Scenario: 成功检测到人脸

- **WHEN** 画面中存在一张正面人脸时
- **THEN** 系统 SHALL 返回 468 个面部关键点的坐标
- **AND** 检测延迟 SHALL 不超过 33ms（保证 30fps 处理速度）

#### Scenario: 未检测到人脸

- **WHEN** 画面中无人脸或人脸角度过大无法识别时
- **THEN** 系统 SHALL 返回空结果
- **AND** 不影响主循环的继续运行

### Requirement: ROI 区域提取

系统 SHALL 基于面部关键点坐标提取前额和双颊的感兴趣区域（ROI），计算各区域 RGB 通道均值。

#### Scenario: 提取三个 ROI 区域

- **WHEN** 成功检测到面部关键点时
- **THEN** 系统 SHALL 提取前额区域（landmarks 10, 338, 297, 67 围成的多边形）
- **AND** 提取左脸颊区域和右脸颊区域
- **AND** 计算每个 ROI 区域内所有像素的 R、G、B 通道均值

#### Scenario: ROI 区域过小

- **WHEN** 人脸距离摄像头过远导致 ROI 区域面积小于 100 像素时
- **THEN** 系统 SHALL 标记该帧为无效
- **AND** 不将该帧数据送入信号处理流水线
