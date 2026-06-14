# 第 1 月学习指南：数学与信号处理地基

## Week 1：概率与信息论

**目标**：理解 AWGN/衰落信道下 BER 曲线形态

| 天 | 内容 | 实践 |
|----|------|------|
| 1-2 | 随机变量、高斯/瑞利/莱斯分布 | 手推 BPSK 在 AWGN 下 BER 公式 |
| 3 | SNR、Eb/N0、香农容量 | 画 capacity vs SNR |
| 4-5 | 衰落信道模型 | 运行 `week1_ber_simulation.py` |
| 6-7 | 复习 + 笔记 | 能解释「高 SNR 下 BER 指数下降」 |

**验收**：输出 `outputs/week1_ber_curves.png`，口述 BER 公式推导。

## Week 2：DSP 与 OFDM

| 天 | 内容 | 实践 |
|----|------|------|
| 1-2 | DFT/FFT 原理 | 阅读 `week2_ofdm_simulation.py` 中 FFT 实现 |
| 3-4 | OFDM、循环前缀 | 运行 OFDM 仿真，观察 ISI/ICI |
| 5 | 窗函数、FIR | 对比不同 CP 长度 |
| 6-7 | 时频图绘制 | 输出 `outputs/week2_ofdm_spectrum.png` |

**验收**：说明 CP 如何消除 ISI。

## Week 3：收发链路

| 天 | 内容 | 实践 |
|----|------|------|
| 1-2 | 匹配滤波、载波同步 | `week3_qpsk_transceiver.py` |
| 3-4 | 符号定时、CFO 估计 | 注入 CFO/定时误差观察 BER |
| 5-7 | 画 PHY 框图 | 提交 `docs/month1/phy_block_diagram.md` |

## Week 4：LTE PSS/SSS 小项目

| 天 | 内容 | 实践 |
|----|------|------|
| 1-3 | 读 TS 36.211 §6.11 | 理解 PSS/SSS 序列生成 |
| 4-6 | 实现检测仿真 | `week4_lte_pss_sss.py` |
| 7 | GitHub README | 完善 `phy-foundation/README.md` |

**参考标准**：3GPP TS 36.211 Section 6.11 (Synchronization signals)
