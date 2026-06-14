# 通信基带芯片 (Modem) 架构

> 第 3 月 Week 10 核心资料 — 对应 JD 中「芯片 Bringup」「L1 软件」「加速器」等关键词

## SoC 总体架构

```
┌─────────────┐     Shared Memory / IPC      ┌──────────────────────┐
│  AP (应用)   │◄────────────────────────────►│  Modem 子系统         │
│ Cortex-A    │                              │  (基带 + 协议栈)       │
└─────────────┘                              └──────────┬───────────┘
                                                        │
                                               ┌────────▼───────────┐
                                               │  RFIC / Transceiver │
                                               └────────────────────┘
```

## Modem 子系统内部

| 组件 | 职责 | 典型实现 |
|------|------|----------|
| L2/L3 协议栈 | MAC/RLC/PDCP/RRC/NAS | ARM Cortex-A |
| L1C (Control) | 调度、状态机、时序 | ARM / 小核 |
| L1D (Data) | 样本级 PHY 处理 | DSP + C |
| HW Accelerator | FFT、LDPC、Polar | ASIC IP |
| RF 驱动 | IQ 样本、AGC、校准 | 内核驱动 |

## 处理器选型

- **ARM Cortex-A**：协议栈、高层 L1 控制
- **ARM Cortex-R**：硬实时 L1 时序
- **矢量 DSP (CEVA/BCE/Tensilica)**：PHY 热点算法、汇编优化
- **硬件加速器**：固定功能、低功耗、高吞吐

## L1 时序概念

- **TTI / Slot / Symbol**：NR 以 slot 为基本调度单位 (μ=0 时 1ms)
- **Timing Advance**：UE 上行对齐
- **DRX**：非连续接收，降低功耗 (JD 高频词)
- **HARQ**：重传进程，PHY 与 MAC 交互

## 软件 vs 硬件加速器 Trade-off

| 模块 | 倾向软件 | 倾向硬件 |
|------|----------|----------|
| 同步/搜索 | 初期/小带宽 | 大规模 MIMO |
| FFT/IFFT | 原型 | 量产 |
| LDPC/Polar | 短码 | 长码高吞吐 |
| MIMO 检测 | 2x2 小矩阵 | 8x8+ |

## Bringup 流程

```
算法浮点仿真 → 定点 bit-exact 模型 → FPGA 验证 → ASIC tape-out
     → 驱动集成 → 实网 IOT → 认证/集采
```

## 多模与共存

- LTE/NR 双连接 (EN-DC)
- NR + WiFi DBS/Coexistence
- 卫星 NTN：多普勒预补偿、长 RTT HARQ (3GPP R17/R18)

## 参考公司与开源

- 芯片：展锐、创芯慧联、高通、联发科、恒玄
- 开源：srsRAN、OpenAirInterface
- 文档：ShareTechnote、3GPP TS 38.211/213

## UE PHY 软件分层图 (自绘练习)

```
┌─────────────────────────────────────────┐
│ RRC / NAS (非 PHY，但下发配置)            │
├─────────────────────────────────────────┤
│ MAC (调度 HARQ、资源分配)                 │
├─────────────────────────────────────────┤
│ L1C: 小区搜索、RACH、测量、睡眠           │
├─────────────────────────────────────────┤
│ L1D: PDSCH/PUSCH 解调/调制、CSI          │
├──────────────┬──────────────────────────┤
│ DSP SW       │ HWA: FFT / LDPC / Polar  │
└──────────────┴──────────────────────────┘
         ▲ IQ samples ▲
         └──── RF Driver ────┘
```
