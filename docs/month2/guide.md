# 第 2 月学习指南：3GPP 协议与物理层模块

## Week 5：LTE PHY

- **标准**：TS 36.211 (帧结构/OFDM)、36.212 (信道编码)
- **模块**：PSS/SSS、CRS、PDSCH/PUSCH
- **实践**：阅读 `nr_downlink_sim/lte_sync.py`，对照 srsRAN `lib/src/phy`

## Week 6：5G NR PHY

- **标准**：TS 38.211 (numerology/SSB/DM-RS)、38.212 (LDPC/Polar)
- **实践**：运行 `nr_ssb_detection.py`

## Week 7：关键算法

- 信道估计 LS/MMSE → `channel_estimation.py`
- 均衡 ZF/MMSE → `equalization.py`
- LDPC 译码原理 → `ldpc_decoder.py` (简化 BP)

## Week 8：综合项目

- 运行 `nr_downlink_chain.py`：SSB → 信道估计 → 均衡 → QPSK 解调
- 输出模块文档标注 3GPP 章节号

## 3GPP 章节对照

| 模块 | LTE | NR |
|------|-----|-----|
| 同步信号 | 36.211 §6.11 | 38.211 §4.3 |
| 参考信号 | 36.211 §6.10 | 38.211 §4.4 |
| 信道编码 | 36.212 | 38.212 |
| PDSCH | 36.211 §6.4 | 38.211 §4.1 |
