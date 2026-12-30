/* SPDX-License-Identifier: GPL-3.0-or-later
 * Producto de matrices de CLIP. La ruta AVX2 se elige tras comprobar el procesador.
 */
#include <immintrin.h>
#include "limites.h"

__attribute__((target("avx2,fma")))
static void vectorial(const float *a,const float *b,float *c,int m,int k,int n) {
    for(int j=0;j<n;j+=16) {
        const float *bloque=b+j*k;
        for(int i=0;i<m;i+=5) {
            __m256 p[5],q[5];
            for(int t=0;t<5;t++) p[t]=q[t]=_mm256_setzero_ps();
            int alto=m-i<5?m-i:5;
            for(int l=0;l<k;l++) {
                __m256 u=_mm256_loadu_ps(bloque+l*16);
                __m256 v=_mm256_loadu_ps(bloque+l*16+8);
                for(int t=0;t<5;t++) {
                    __m256 x=_mm256_set1_ps(a[(i+(t<alto?t:0))*k+l]);
                    p[t]=_mm256_fmadd_ps(x,u,p[t]);
                    q[t]=_mm256_fmadd_ps(x,v,q[t]);
                }
            }
            for(int t=0;t<alto;t++) {
                _mm256_storeu_ps(c+(i+t)*n+j,p[t]);
                _mm256_storeu_ps(c+(i+t)*n+j+8,q[t]);
            }
        }
    }
}

int admite_bloques(void) {
    return !!(__builtin_cpu_supports("avx2") && __builtin_cpu_supports("fma"));
}

int pf_producto_v2(const void *pa,size_t na,const void *pb,size_t nb,void *pc,size_t nc,
                   int m,int k,int n,int bloques) {
    if(!pf_matrices(pa,na,pb,nb,pc,nc,m,k,n)) return -1;
    if(bloques!=(admite_bloques() && n%16==0)) return -1;
    const float *restrict a=pa;
    const float *restrict b=pb;
    float *restrict c=pc;
    if(bloques) {
        vectorial(a,b,c,m,k,n);
        return 0;
    }
    for(int i=0;i<m;++i) {
        for(int j=0;j<n;++j) c[i*n+j]=0.f;
        for(int l=0;l<k;++l) {
            float x=a[i*k+l];
            for(int j=0;j<n;++j) c[i*n+j]+=x*b[l*n+j];
        }
    }
    return 0;
}
