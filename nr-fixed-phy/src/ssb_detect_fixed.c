#include "ssb_detect_fixed.h"

int32_t pss_correlate_fixed(const cplx_q15_t *rx, const cplx_q15_t *ref, int len) {
    q15_acc_t acc_re = 0;
    q15_acc_t acc_im = 0;
    for (int i = 0; i < len; i++) {
        acc_re += (q15_acc_t)rx[i].re * ref[i].re + (q15_acc_t)rx[i].im * ref[i].im;
        acc_im += (q15_acc_t)rx[i].im * ref[i].re - (q15_acc_t)rx[i].re * ref[i].im;
    }
    return (int32_t)((acc_re >> Q15_SHIFT) * (acc_re >> Q15_SHIFT) +
                     (acc_im >> Q15_SHIFT) * (acc_im >> Q15_SHIFT));
}
