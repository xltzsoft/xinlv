## ADDED Requirements

### Requirement: 带通滤波

系统 SHALL 对提取的 rPPG 信号应用带通滤波，仅保留脉搏频率范围内的信号分量。

#### Scenario: 正常滤波

- **WHEN** 接收到 POS 算法输出的脉搏信号时
- **THEN** 系统 SHALL 应用 4 阶 Butterworth 带通滤波器
- **AND** 通带范围 SHALL 为 0.7 Hz 至 3.5 Hz（对应 42-210 BPM）
- **AND** 滤波后信号 SHALL 保持与原始信号相同的长度

### Requirement: 频谱分析与心率估计

系统 SHALL 对滤波后的信号进行 FFT 频谱分析，通过检测主频来估计心率。

#### Scenario: 成功估计心率

- **WHEN** 滤波后的信号长度 ≥ 5 秒（约 150 帧）时
- **THEN** 系统 SHALL 对信号执行 FFT 变换
- **AND** 在 0.7-3.5 Hz 频率范围内查找功率谱密度最大的峰值
- **AND** 将峰值频率乘以 60 得到心率值（BPM）
- **AND** BPM 值 SHALL 为整数

#### Scenario: 信号不足无法估计

- **WHEN** 有效信号长度不足 5 秒时
- **THEN** 系统 SHALL 返回 None 表示暂无心率数据

### Requirement: 信号质量评估

系统 SHALL 评估信号质量，判断心率估计是否可靠。

#### Scenario: 高质量信号

- **WHEN** FFT 频谱中主峰值与次峰值的功率比 ≥ 2.0 时
- **THEN** 系统 SHALL 标记当前心率为"可靠"

#### Scenario: 低质量信号

- **WHEN** FFT 频谱中主峰值与次峰值的功率比 < 2.0 时
- **THEN** 系统 SHALL 标记当前心率为"不稳定"
- **AND** 可视化界面 SHALL 显示相应警告提示

### Requirement: 心率更新频率

系统 SHALL 以固定间隔更新心率估计值。

#### Scenario: 定时更新

- **WHEN** 系统持续运行时
- **THEN** 心率估计 SHALL 每 1 秒更新一次
- **AND** 使用最近 10 秒的信号窗口进行计算
