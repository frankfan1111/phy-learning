# 通信物理层开发工程师 · 4 个月学习仓库

基于 Boss 直聘 / 猎聘 2025–2026 岗位调研，面向「已在行业内、基础需补强、芯片知识需深入」工程师的系统学习路径。

## 仓库结构

| 目录 | 对应月份 | 内容 |
|------|----------|------|
| [docs/](docs/) | 全周期 | 技能地图、每周学习指南、Modem 芯片架构 |
| [phy-foundation/](phy-foundation/) | 第 1 月 | BER/OFDM/QPSK/LTE PSS-SSS 仿真 |
| [nr-downlink-sim/](nr-downlink-sim/) | 第 2 月 | LTE/NR 协议模块 + 下行链路仿真 |
| [nr-fixed-phy/](nr-fixed-phy/) | 第 3 月 | 定点 C 实现 + SSB 检测 |
| [dl-channel-est/](dl-channel-est/) | 第 4 月 | AI 信道估计 (CNN vs LS/MMSE) |
| [srsran-lab/](srsran-lab/) | 第 4 月 | srsRAN 编译与 PHY 模块实战指南 |
| [tools/job_scraper/](tools/job_scraper/) | 可选 | Boss/猎聘岗位爬虫与技能词频分析 |

## 快速开始

```bash
# Python 仿真环境（Month 1/2/4）
cd phy-foundation && pip install -r requirements.txt
python week1_ber_simulation.py
python week2_ofdm_simulation.py
python week3_qpsk_transceiver.py
python week4_lte_pss_sss.py

# Month 2
cd ../nr-downlink-sim && pip install -r requirements.txt
python nr_downlink_chain.py

# Month 3 定点 C
cd ../nr-fixed-phy && make && make test

# Month 4 AI
cd ../dl-channel-est && pip install -r requirements.txt
python train_cnn_channel_est.py

# 岗位爬虫
cd ../tools/job_scraper && pip install -r requirements.txt
python scraper.py --keywords "物理层,基带,5G PHY"
```

## 学习节奏（在职）

- 周一/三/五：理论 + 读 3GPP（2h/天）
- 周二/四：编码实践（2h/天）
- 周六：项目实战（4h）
- 周日：复习笔记（2h）

## 作品集三件套（求职用）

1. **phy-foundation** — MATLAB/Python 链路仿真 + PSS/SSS 检测
2. **nr-fixed-phy** — 定点 C + 性能报告
3. **dl-channel-est** — 深度学习信道估计对比实验

## 简历关键词

`C/C++` · `3GPP 38.211` · `OFDM/MIMO/LDPC` · `定点化` · `ARM/DSP` · `MATLAB/Python` · `Git`
