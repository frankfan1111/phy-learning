# phy-foundation — 第 1 月项目

概率/DSP/OFDM 基础 + LTE PSS/SSS 小区搜索仿真。

## 运行

```bash
pip install -r requirements.txt
python week1_ber_simulation.py
python week2_ofdm_simulation.py
python week3_qpsk_transceiver.py
python week4_lte_pss_sss.py --snr-db 5
```

输出图保存在 `outputs/` 目录。

## 模块说明

| 脚本 | 对应周 | 核心知识点 |
|------|--------|------------|
| `week1_ber_simulation.py` | Week 1 | AWGN/Rayleigh BER、Eb/N0 |
| `week2_ofdm_simulation.py` | Week 2 | FFT、CP、多径 ISI |
| `week3_qpsk_transceiver.py` | Week 3 | RRC 脉冲、CFO、定时 |
| `week4_lte_pss_sss.py` | Week 4 | TS 36.211 PSS/SSS、PCI |

## 验收清单

- [ ] 能口述 BPSK 在 AWGN 下 BER 公式
- [ ] 能解释 CP 如何消除 OFDM 符号间干扰
- [ ] 能画出单载波 QPSK 收发框图
- [ ] 能说明 PCI = 3×N_ID^1 + N_ID^2 的计算方式

## 参考标准

- 3GPP TS 36.211 Section 6.11 (Synchronization signals)
