/**
 * Fixed-point radix-2 FFT (Q15 complex).
 * Educational implementation for PHY learning.
 */
#ifndef FFT_FIXED_H
#define FFT_FIXED_H

#include <stdint.h>
#include "fixed_point.h"

typedef struct {
    q15_t re;
    q15_t im;
} cplx_q15_t;

void fft_fixed(cplx_q15_t *buf, int n, int inverse);

#endif /* FFT_FIXED_H */
