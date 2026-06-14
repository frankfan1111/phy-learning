#include "fft_fixed.h"
#include <math.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

static void bit_reverse(cplx_q15_t *buf, int n) {
    int j = 0;
    for (int i = 0; i < n; i++) {
        if (i < j) {
            cplx_q15_t t = buf[i];
            buf[i] = buf[j];
            buf[j] = t;
        }
        int m = n >> 1;
        while (j & m) {
            j ^= m;
            m >>= 1;
        }
        j ^= m;
    }
}

void fft_fixed(cplx_q15_t *buf, int n, int inverse) {
    bit_reverse(buf, n);
    for (int len = 2; len <= n; len <<= 1) {
        int half = len >> 1;
        float angle = (inverse ? 2.0f : -2.0f) * (float)M_PI / (float)len;
        q15_t wlen_re = float_to_q15(cosf(angle));
        q15_t wlen_im = float_to_q15(sinf(angle));
        for (int i = 0; i < n; i += len) {
            q15_t w_re = Q15_ONE;
            q15_t w_im = 0;
            for (int j = 0; j < half; j++) {
                cplx_q15_t u = buf[i + j];
                q15_t t_re = q15_mul(w_re, buf[i + j + half].re) - q15_mul(w_im, buf[i + j + half].im);
                q15_t t_im = q15_mul(w_re, buf[i + j + half].im) + q15_mul(w_im, buf[i + j + half].re);
                cplx_q15_t t = { t_re, t_im };
                buf[i + j].re = q15_add(u.re, t.re);
                buf[i + j].im = q15_add(u.im, t.im);
                buf[i + j + half].re = q15_sat((q15_acc_t)u.re - (q15_acc_t)t.re);
                buf[i + j + half].im = q15_sat((q15_acc_t)u.im - (q15_acc_t)t.im);
                q15_t nw_re = q15_mul(w_re, wlen_re) - q15_mul(w_im, wlen_im);
                q15_t nw_im = q15_mul(w_re, wlen_im) + q15_mul(w_im, wlen_re);
                w_re = nw_re;
                w_im = nw_im;
            }
        }
    }
    if (inverse) {
        for (int i = 0; i < n; i++) {
            buf[i].re = (q15_t)((q15_acc_t)buf[i].re / n);
            buf[i].im = (q15_t)((q15_acc_t)buf[i].im / n);
        }
    }
}
