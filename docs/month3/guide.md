# 第 3 月学习指南：定点 C、通信芯片与 DSP 优化

## Week 9：定点化

- Q15/Q31 格式、饱和运算
- 实践：`nr-fixed-phy/` 将 FFT/均衡改写为定点 C
- 验收：定点 vs 浮点 BER 差距 < 0.5 dB

## Week 10：Modem 芯片架构

- 阅读 [modem-chip-architecture.md](modem-chip-architecture.md)
- 画 UE PHY 软件分层图

## Week 11：DSP 优化

- NEON/SIMD、Cache、内存对齐
- 阅读 `nr-fixed-phy/src/fft_fixed.c`

## Week 12：综合项目

```bash
cd nr-fixed-phy && make && make test
```

输出性能报告：MIPS、内存、延迟。
