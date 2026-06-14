# srsRAN PHY 实战实验室

第 4 月 Week 13：编译开源 PHY 栈并阅读/修改模块。

## 环境要求

- Ubuntu 22.04 / WSL2 推荐 (Windows 原生编译较复杂)
- CMake >= 3.15, GCC >= 9, libfftw3, libmbedtls, libsctp

## 编译 srsRAN 4G/5G

```bash
sudo apt install -y build-essential cmake libfftw3-dev libmbedtls-dev libsctp-dev libyaml-cpp-dev libgtest-dev
git clone https://github.com/srsran/srsRAN_4G.git
cd srsRAN_4G
mkdir build && cd build
cmake ../ -DCMAKE_BUILD_TYPE=Release -DENABLE_ZEROMQ=ON
make -j$(nproc)
sudo make install
sudo ldconfig
```

验证：

```bash
srsue --version
```

## 关键源码路径

| 路径 | 内容 |
|------|------|
| `lib/src/phy/sync/` | PSS/SSS 同步 |
| `lib/src/phy/ch_estimation/` | 信道估计 |
| `lib/src/phy/equalization/` | 均衡 |
| `lib/src/phy/fec/` | Turbo/LDPC |
| `lib/src/phy/phch/` | PDSCH/PUSCH |

## 推荐练习

### 练习 1：阅读 PSS 检测

1. 打开 `lib/src/phy/sync/sync_pss.c`
2. 对照 3GPP TS 36.211 §6.11
3. 在本仓库 `nr-downlink-sim/lte_sync.py` 中对比实现差异

### 练习 2：修改 SNR 打印

1. 在 UE PHY 接收链路边界添加 SNR 估计 log
2. 重新编译 `srsue`
3. 用 ZMQ 虚拟射频跑 attach 流程

### 练习 3：ZMQ 无硬件测试

```bash
# Terminal 1: EPC + eNB
srsepc
srsenb --rf.device_name=zmq --rf.device_args=fail_on_disconnect=true,tx_port=tcp://*:2000,rx_port=tcp://localhost:2001,id=enb,base_srate=23.04e6

# Terminal 2: UE
srsue --rf.device_name=zmq --rf.device_args=tx_port=tcp://*:2001,rx_port=tcp://localhost:2000,id=ue,base_srate=23.04e6
```

## 与 nr-fixed-phy 对照

| srsRAN (浮点 C++) | nr-fixed-phy (定点 C) |
|-------------------|------------------------|
| `dfe/` OFDM | `fft_fixed.c` |
| `chest/` | `channel_estimation.py` → 定点化 |
| `sync/` | `ssb_detect_fixed.c` |

## 验收

- [ ] 成功编译 srsRAN
- [ ] 阅读至少 2 个 PHY 模块源码并写笔记
- [ ] (可选) ZMQ 跑通 UE attach

## 参考

- [srsRAN 文档](https://docs.srsran.com/)
- [OpenAirInterface](https://gitlab.eurecom.fr/oai/openairinterface5g)
