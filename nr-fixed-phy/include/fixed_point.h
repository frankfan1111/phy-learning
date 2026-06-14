/**
 * Fixed-point arithmetic for PHY (Q15 format).
 * Q15: 1 sign bit, 15 fractional bits, range ~[-1, 1).
 */
#ifndef FIXED_POINT_H
#define FIXED_POINT_H

#include <stdint.h>

#define Q15_SHIFT 15
#define Q15_ONE   (1 << Q15_SHIFT)

typedef int16_t q15_t;
typedef int32_t q15_acc_t;

static inline q15_t float_to_q15(float x) {
    if (x >= 1.0f) return (q15_t)(Q15_ONE - 1);
    if (x <= -1.0f) return (q15_t)(-Q15_ONE);
    return (q15_t)(x * Q15_ONE);
}

static inline float q15_to_float(q15_t x) {
    return (float)x / (float)Q15_ONE;
}

static inline q15_t q15_mul(q15_t a, q15_t b) {
    q15_acc_t prod = (q15_acc_t)a * (q15_acc_t)b;
    return (q15_t)(prod >> Q15_SHIFT);
}

static inline q15_t q15_sat(q15_acc_t x) {
    if (x > (Q15_ONE - 1)) return (q15_t)(Q15_ONE - 1);
    if (x < -Q15_ONE) return (q15_t)(-Q15_ONE);
    return (q15_t)x;
}

static inline q15_t q15_add(q15_t a, q15_t b) {
    return q15_sat((q15_acc_t)a + (q15_acc_t)b);
}

#endif /* FIXED_POINT_H */
