#include "eq_fixed.h"

cplx_q15_t equalize_mmse_fixed(cplx_q15_t y, cplx_q15_t h) {
    /* ZF: y * conj(h) / |h|^2 — simplified Q15 */
    q15_t h2 = q15_add(q15_mul(h.re, h.re), q15_mul(h.im, h.im));
    if (h2 == 0) h2 = 1;
    q15_t num_re = q15_mul(y.re, h.re) + q15_mul(y.im, h.im);
    q15_t num_im = q15_mul(y.im, h.re) - q15_mul(y.re, h.im);
    cplx_q15_t out;
    out.re = q15_sat(((q15_acc_t)num_re << Q15_SHIFT) / h2);
    out.im = q15_sat(((q15_acc_t)num_im << Q15_SHIFT) / h2);
    return out;
}
