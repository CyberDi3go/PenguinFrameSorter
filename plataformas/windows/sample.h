/* SPDX-License-Identifier: GPL-3.0-or-later
 * Synthetic acceptance fixture. No paths, files or persistent state.
 * Prueba sintética sin rutas, archivos ni estado persistente.
 */
#ifndef PFSORTER_SAMPLE_H
#define PFSORTER_SAMPLE_H
#include <stdint.h>
#include <stddef.h>

enum { TL_COUNT=7, TL_CAPACITY=512, TL_HASH=32 };
struct tl_item { uint32_t size; uint8_t bytes[TL_CAPACITY]; };
struct tl_sample { uint32_t count; struct tl_item items[TL_COUNT]; };
typedef int (*tl_hash_fn)(const uint8_t *,uint32_t,uint8_t *);

static void tl_generate(struct tl_sample *x) {
    const unsigned int scene[TL_COUNT]={1,1,1,2,3,3,4};
    x->count=TL_COUNT;
    for(unsigned int i=0;i<TL_COUNT;i++) {
        struct tl_item *a=&x->items[i];
        a->size=scene[i]==4 ? TL_CAPACITY-1 : TL_CAPACITY;
        for(unsigned int j=0;j<TL_CAPACITY;j++) a->bytes[j]=(uint8_t)(j%253);
        /* Same length, different final byte. The fourth group has a different length. */
        a->bytes[TL_CAPACITY-1]=(uint8_t)scene[i];
    }
}
static int tl_same(const uint8_t *x,const uint8_t *y,uint32_t n) {
    for(uint32_t i=0;i<n;i++) if(x[i]!=y[i]) return 0;
    return 1;
}
static int tl_count(const struct tl_sample *x,tl_hash_fn digest) {
    if(!x || !digest || x->count!=TL_COUNT) return -1;
    uint8_t hashes[TL_COUNT][TL_HASH];
    int distinct=0;
    for(unsigned int i=0;i<TL_COUNT;i++) {
        const struct tl_item *file=&x->items[i];
        if(!file->size || file->size>TL_CAPACITY || !digest(file->bytes,file->size,hashes[i])) return -1;
        int seen=0;
        for(unsigned int j=0;j<i;j++) {
            const struct tl_item *other=&x->items[j];
            if(file->size==other->size && tl_same(hashes[i],hashes[j],TL_HASH)
               && tl_same(file->bytes,other->bytes,file->size)) {
                seen=1;
                break;
            }
        }
        distinct+=!seen;
    }
    return distinct;
}
#endif
