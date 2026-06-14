#ifndef EQ_FIXED_H
#define EQ_FIXED_H

#include "fft_fixed.h"

/** MMSE-style equalization: y / h (simplified, one-tap). */
cplx_q15_t equalize_mmse_fixed(cplx_q15_t y, cplx_q15_t h);

#endif /* EQ_FIXED_H */
