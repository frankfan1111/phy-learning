# nr-downlink-sim — 第 2 月项目

LTE/NR 3GPP 协议模块 + 5G 下行链路级仿真。

## 运行

```bash
pip install -r requirements.txt
python nr_ssb_detection.py --snr-db 5
python nr_downlink_chain.py
```

## 模块与 3GPP 对照

| 文件 | 标准章节 | 功能 |
|------|----------|------|
| `lte_sync.py` | 36.211 §6.11 / 38.211 §4.3 | PSS/SSS 生成与检测 |
| `channel_estimation.py` | 38.211 DM-RS | LS/MMSE 信道估计 |
| `equalization.py` | — | ZF/MMSE 均衡 |
| `ldpc_decoder.py` | 38.212 | 简化 BP 译码 |
| `nr_downlink_chain.py` | 综合 | SSB→CE→EQ→QPSK |

## Modem 分层 (L1)

```
L2 (MAC/RLC) → L1C (控制) → L1D (数据路径) → HW Accelerator (FFT/LDPC)
```

## 验收

- [ ] 能说明 SSB 中 PSS/SSS/PBCH 的作用
- [ ] 能对比 LS 与 MMSE 信道估计
- [ ] 能运行完整下行链路并解读 BER 曲线
