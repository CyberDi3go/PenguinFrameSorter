/* SPDX-License-Identifier: GPL-3.0-or-later
 * Host-portable unit tests for the seven in-memory inputs, including a
 * deliberately uninformative test double. No digest is trusted as equality.
 */
#include "sample.h"
#include <assert.h>

static int unavailable(const uint8_t *p,uint32_t n,uint8_t *out) {
    (void)p;(void)n;(void)out;
    return 0;
}
static int test_double(const uint8_t *p,uint32_t n,uint8_t *out) {
    (void)p;(void)n;
    for(int i=0;i<TL_HASH;i++) out[i]=0;
    return 1;
}
int main(void) {
    struct tl_sample x;
    tl_generate(&x);
    assert(tl_count(&x,test_double)==4);
    assert(tl_count(&x,unavailable)==-1);
    x.items[2].bytes[TL_CAPACITY-1]=99;
    assert(tl_count(&x,test_double)==5);
    x.items[2].size=TL_CAPACITY+1;
    assert(tl_count(&x,test_double)==-1);
    x.items[2].size=0;
    assert(tl_count(&x,test_double)==-1);
    tl_generate(&x);
    x.count=TL_COUNT+1;
    assert(tl_count(&x,test_double)==-1);
    return 0;
}
