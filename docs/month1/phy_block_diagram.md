# PHY 收发链路框图 (Week 3)

## 发送端

```
比特流 → 编码 → 交织 → 调制(QPSK) → 脉冲成形(RRC) → 上变频 → 功放 → 天线
```

## 接收端

```
天线 → LNA → 下变频 → AGC → 匹配滤波(RRC) → 符号采样
     → 载波频偏估计/补偿(CFO)
     → 符号定时同步
     → 均衡(单载波) / FFT(OFDM)
     → 软/硬解调 → 解交织 → 译码 → 比特流
```

## 各模块输入输出

| 模块 | 输入 | 输出 |
|------|------|------|
| 调制 | 比特 {0,1} | 复符号 a_k |
| 脉冲成形 | 符号序列 | 连续时间波形 s(t) |
| 信道 | s(t) | r(t) = h*s(t) + n(t) |
| 匹配滤波 | r(t) | 最大化 SNR 的采样点 |
| CFO 补偿 | 旋转相位 exp(j2πΔf·n) | 校正后符号 |
| OFDM FFT | 时域+CP | 频域子载波 Y[k] |

## LTE/NR 扩展

- LTE: PSS/SSS 完成粗同步 → CRS/DM-RS 信道估计 → PDSCH 解调
- NR: SSB (PSS+SSS+PBCH) → PDCCH blind decode → PDSCH + LDPC decode
