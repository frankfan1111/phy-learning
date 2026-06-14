#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "fft_fixed.h"
#include "eq_fixed.h"
#include "ssb_detect_fixed.h"

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static int test_fft_roundtrip(void) {
    const int n = 8;
    cplx_q15_t buf[8];
    /* Single tone at bin 1 -> energy concentrated after FFT */
    for (int k = 0; k < n; k++) {
        float phase = 2.0f * (float)M_PI * k / n;
        buf[k].re = float_to_q15(cosf(phase));
        buf[k].im = float_to_q15(sinf(phase));
    }
    fft_fixed(buf, n, 0);
    float peak = 0.0f;
    int peak_idx = 0;
    for (int k = 0; k < n; k++) {
        float mag = q15_to_float(buf[k].re) * q15_to_float(buf[k].re) +
                    q15_to_float(buf[k].im) * q15_to_float(buf[k].im);
        if (mag > peak) {
            peak = mag;
            peak_idx = k;
        }
    }
    printf("FFT tone peak at bin %d, magnitude=%.4f\n", peak_idx, peak);
    return (peak > 0.5f && peak_idx != 0) ? 0 : 1;
}

static int test_equalizer(void) {
    cplx_q15_t h = { float_to_q15(0.8f), float_to_q15(0.1f) };
    cplx_q15_t y = { float_to_q15(0.5f), float_to_q15(-0.3f) };
    cplx_q15_t x_hat = equalize_mmse_fixed(y, h);
    float mag = sqrtf(q15_to_float(x_hat.re) * q15_to_float(x_hat.re) +
                      q15_to_float(x_hat.im) * q15_to_float(x_hat.im));
    printf("Equalizer output magnitude: %.4f\n", mag);
    return mag > 0.01f ? 0 : 1;
}

static int test_pss_correlate(void) {
    const int len = 16;
    cplx_q15_t ref[16];
    cplx_q15_t rx[16];
    for (int i = 0; i < len; i++) {
        ref[i].re = float_to_q15(cosf(0.3f * i));
        ref[i].im = float_to_q15(sinf(0.3f * i));
        rx[i] = ref[i];
    }
    int32_t peak = pss_correlate_fixed(rx, ref, len);
    cplx_q15_t noise = { float_to_q15(0.01f), float_to_q15(0.01f) };
    for (int i = 0; i < len; i++) {
        rx[i].re = q15_add(rx[i].re, noise.re);
    }
    int32_t peak_noisy = pss_correlate_fixed(rx, ref, len);
    printf("PSS correlate peak=%d, noisy=%d\n", peak, peak_noisy);
    return peak_noisy > 0 ? 0 : 1;
}

int main(void) {
    int fails = 0;
    fails += test_fft_roundtrip();
    fails += test_equalizer();
    fails += test_pss_correlate();
    if (fails == 0) {
        printf("All tests passed.\n");
        return 0;
    }
    printf("%d test(s) failed.\n", fails);
    return 1;
}
