# dl-channel-est — 第 4 月 AI+PHY 项目

深度学习 OFDM 信道估计，对比 LS/MMSE 传统方法。

## 运行

```bash
pip install -r requirements.txt
python train_cnn_channel_est.py --epochs 15
python compare_ls_mmse_dl.py
```

## 架构

- **输入**：LS 导频估计插值后的频域 grid (2 × N_fft)
- **网络**：1D CNN (Conv1d × 3)
- **输出**：完整信道频率响应 (2 × N_fft)
- **损失**：MSE

## AI+PHY 原则

工业界倾向 **Hybrid Receiver**（Expert + NN），而非纯黑盒：

- 传统模块保证可解释性与 3GPP 对接
- NN 替换高误差子模块（如高速移动信道估计、非线性 PA 补偿）

## 延伸阅读

- MATLAB [AI-Native Fully Convolutional Receiver (DeepRx)](https://www.mathworks.com/help/5g/ug/ai-native-fully-convolutional-receiver.html)
- EqDeepRx (2026): MIMO 可扩展混合接收机

## 验收

- [ ] 训练收敛，CNN NMSE 在中低 SNR 优于 LS
- [ ] 能解释为何 DL 需要大量仿真数据训练
- [ ] 能讨论定点部署 CNN 的挑战 (量化、算力)
