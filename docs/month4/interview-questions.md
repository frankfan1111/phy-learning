# PHY 开发面试模拟题

## 流程类

1. **描述从 RSSI 到 PDSCH 解调的完整流程**
   - 小区搜索 (PSS/SSS) → PBCH/MIB → SIB → RRC 配置 → PDCCH 盲检 → PDSCH + DM-RS → 信道估计 → 均衡 → 软解调 → LDPC 译码

2. **NR SSB 包含哪些信号？各自作用？**
   - PSS：时频同步、N_ID^2
   - SSS：N_ID^1，与 PSS 组成 PCI
   - PBCH：MIB，初始接入

## 定位类

3. **LDPC 译码失败如何定位？**
   - 查 LLR 输入、HARQ 重传次数、MCS/TBS 配置
   - 对比浮点/定点模型 BER
   - 查 DM-RS 信道估计质量、CQI/PMI 上报

4. **定点化后 EVM 变差怎么查？**
   - 检查 Q 格式、饱和点、缩放因子
   - 对比 bit-exact 参考模型
   - 查 FFT/旋转因子精度

## 芯片类

5. **Modem 中 L1C 和 L1D 的分工？**
   - L1C：控制、调度、状态机
   - L1D：样本级数据处理，调用 DSP/HWA

6. **何时用硬件加速器而非 DSP 软件？**
   - 高吞吐固定功能 (LDPC/FFT)、量产功耗约束

## AI 类

7. **为什么工业界倾向 Hybrid Receiver (Expert + NN)？**
   - 可解释性、训练数据需求、与 3GPP 模块对接、复杂度可控

8. **哪些 PHY 模块适合深度学习替换？**
   - 信道估计、非线性失真补偿、MIMO 检测；编解码有 GNN 研究但量产谨慎
