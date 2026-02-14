## ADDED Requirements

### Requirement: POS 算法信号提取

系统 SHALL 实现 POS（Plane Orthogonal to Skin）算法，从 RGB 通道时间序列中提取脉搏波信号。

#### Scenario: 正常信号提取

- **WHEN** 连续接收到 ROI 的 RGB 均值数据（至少积累 2 秒数据）时
- **THEN** 系统 SHALL 对 RGB 时间序列进行时域归一化
- **AND** 按照 POS 算法计算 S1 = R/μR - G/μG 和 S2 = R/μR + G/μG - 2·B/μB
- **AND** 通过 α = σ(S1)/σ(S2) 系数加权合成最终脉搏信号 H = S1 + α·S2

#### Scenario: 数据不足

- **WHEN** 信号缓冲区数据不足 2 秒时
- **THEN** 系统 SHALL 返回空信号
- **AND** 继续积累数据

### Requirement: 信号缓冲区管理

系统 SHALL 维护一个固定长度的滑动窗口缓冲区，用于存储最近 N 秒的 RGB 时间序列。

#### Scenario: 缓冲区容量

- **WHEN** 系统运行时
- **THEN** 缓冲区 SHALL 存储最近 10 秒的数据帧
- **AND** 当缓冲区满时，最旧的数据帧 SHALL 被自动移除

#### Scenario: 缓冲区重置

- **WHEN** 人脸检测丢失超过 1 秒时
- **THEN** 系统 SHALL 清空缓冲区
- **AND** 重新开始信号积累
