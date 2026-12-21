#include <stdint.h>
#include <stdbool.h>

// 4-bit nibble: [3]=color (0=orange, 1=blue), [2]=side (0=up, 1=down), [1:0]=dist (0..3)
enum {
    KITE_COLOR_ORANGE = 0u,
    KITE_COLOR_BLUE   = 1u,

    KITE_SIDE_UP      = 0u,
    KITE_SIDE_DOWN    = 1u,

    KITE_DIST_MASK    = 0x3u,
    KITE_NIBBLE_MASK  = 0xFu,
};

typedef struct {
    uint8_t raw;   // [7:4] = outer kite (4b), [3:0] = inner kite (4b)
} KiteAddr8;

_Static_assert(sizeof(KiteAddr8) == 1, "KiteAddr8 must be 8 bits");

static inline uint8_t kite_nibble_pack(uint8_t color, uint8_t side, uint8_t dist) {
    return (uint8_t)(((color & 1u) << 3) | ((side & 1u) << 2) | (dist & KITE_DIST_MASK));
}

static inline uint8_t kite_nibble_color(uint8_t n) { return (n >> 3) & 1u; }
static inline uint8_t kite_nibble_side(uint8_t n)  { return (n >> 2) & 1u; }
static inline uint8_t kite_nibble_dist(uint8_t n)  { return  n       & KITE_DIST_MASK; }

static inline KiteAddr8 kite8_pack(uint8_t outer_nibble, uint8_t inner_nibble) {
    return (KiteAddr8){
        .raw = (uint8_t)(((outer_nibble & KITE_NIBBLE_MASK) << 4) | (inner_nibble & KITE_NIBBLE_MASK))
    };
}

static inline uint8_t kite8_outer(KiteAddr8 a) { return (a.raw >> 4) & KITE_NIBBLE_MASK; }
static inline uint8_t kite8_inner(KiteAddr8 a) { return  a.raw       & KITE_NIBBLE_MASK; }

// Direct field accessors for outer ([7:4]) and inner ([3:0]) levels
static inline uint8_t kite8_outer_color(KiteAddr8 a) { return kite_nibble_color(kite8_outer(a)); }
static inline uint8_t kite8_outer_side(KiteAddr8 a)  { return kite_nibble_side(kite8_outer(a)); }
static inline uint8_t kite8_outer_dist(KiteAddr8 a)  { return kite_nibble_dist(kite8_outer(a)); }

static inline uint8_t kite8_inner_color(KiteAddr8 a) { return kite_nibble_color(kite8_inner(a)); }
static inline uint8_t kite8_inner_side(KiteAddr8 a)  { return kite_nibble_side(kite8_inner(a)); }
static inline uint8_t kite8_inner_dist(KiteAddr8 a)  { return kite_nibble_dist(kite8_inner(a)); }

// Check if at center of the inner kite (dist == 0)
static inline bool kite8_is_inner_center(KiteAddr8 a) {
    return kite8_inner_dist(a) == 0u;
}
