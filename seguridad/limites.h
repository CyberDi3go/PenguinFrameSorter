/* SPDX-License-Identifier: GPL-3.0-or-later
 * CPU, Vulkan and ONNX only receive local, contiguous arrays. Check the
 * caller's byte counts, shapes and alignment before accessing any element.
 * Ownership and lifetime remain with the caller for the entire call.
 */
#ifndef PFSORTER_LIMITES_H
#define PFSORTER_LIMITES_H
#include <stddef.h>
#include <stdint.h>

_Static_assert(sizeof(float)==4 && sizeof(int)==4,"Expected 32-bit array elements");

static inline int pf_tramo(const void *p,size_t bytes,size_t esperado,size_t alineacion) {
    return p && bytes && bytes==esperado && (uintptr_t)p%alineacion==0 &&
           bytes-1<=UINTPTR_MAX-(uintptr_t)p;
}

/* Subtract unsigned integer addresses. No end pointer beyond an allocation. */
static inline int pf_separados(const void *a,size_t na,const void *b,size_t nb) {
    uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;
    return x<=y ? y-x>=na : x-y>=nb;
}

static inline int pf_tres(const void *a,size_t na,const void *b,size_t nb,
                          const void *c,size_t nc) {
    return pf_separados(a,na,b,nb) && pf_separados(a,na,c,nc) &&
           pf_separados(b,nb,c,nc);
}

static inline int pf_matrices(const void *a,size_t na,const void *b,size_t nb,
                              const void *c,size_t nc,unsigned m,unsigned k,unsigned n) {
    /* Bound products before multiplication, including all signed loop indices. */
    if(m<1 || m>1024 || k<1 || k>4096 || n<1 || n>4096) return 0;
    return pf_tramo(a,na,(size_t)m*k*sizeof(float),_Alignof(float)) &&
           pf_tramo(b,nb,(size_t)k*n*sizeof(float),_Alignof(float)) &&
           pf_tramo(c,nc,(size_t)m*n*sizeof(float),_Alignof(float)) &&
           pf_tres(a,na,b,nb,c,nc);
}

#endif
