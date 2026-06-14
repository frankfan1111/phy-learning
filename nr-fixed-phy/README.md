# nr-fixed-phy — 第 3 月项目

定点 C 实现：FFT、MMSE 均衡、PSS 相关检测。

## 编译与测试

```bash
make
make test
```

Windows (无 make)：

```bash
gcc -Wall -O2 -std=c11 -Iinclude -o test_fixed_phy.exe src/fft_fixed.c src/eq_fixed.c src/ssb_detect_fixed.c tests/test_fixed_phy.c -lm
test_fixed_phy.exe
```

## 目录结构

```
include/   fixed_point.h, fft_fixed.h, eq_fixed.h, ssb_detect_fixed.h
src/       定点 C 实现
tests/     单元测试
```

## 定点格式

- **Q15**：1 符号位 + 15 小数位，范围约 [-1, 1)
- 乘法：`q15_mul(a,b)` 右移 15 位
- 饱和：`q15_sat()` 防止溢出

## 性能优化方向 (Week 11)

- ARM NEON 向量化 FFT 蝶形运算
- CEVA intrinsic 替换内层循环
- Cache-friendly 内存布局 (in-place FFT)

## 芯片关联

- 定点 bit-exact 模型是 Modem ASIC Bringup 的前置步骤
- HWA (FFT/LDPC) 通常要求与 L1D 软件数值一致

## 验收

- [ ] `make test` 全部通过
- [ ] 能解释 Q15 与浮点的精度 trade-off
- [ ] 阅读 `docs/month3/modem-chip-architecture.md` 并自绘分层图
