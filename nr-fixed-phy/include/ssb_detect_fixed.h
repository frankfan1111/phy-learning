#ifndef SSB_DETECT_FIXED_H
#define SSB_DETECT_FIXED_H

#include <stdint.h>
#include "fft_fixed.h"

/** Correlate RX against PSS reference (Q15), return peak magnitude squared. */
int32_t pss_correlate_fixed(const cplx_q15_t *rx, const cplx_q15_t *ref, int len);

#endif /* SSB_DETECT_FIXED_H */
