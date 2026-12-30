/* SPDX-License-Identifier: GPL-3.0-or-later
 * ES · Filtro previo, sin llamadas al sistema. La sintaxis no autoriza el
 * acceso a un archivo. Faltan identidad por handle y rechazo de reparse points.
 * EN · Pure preflight only. Passing these checks never authorizes file access.
 * A future broker must still verify volume, file identity and every component
 * by handle, forbid reparse points, and pin a read-only source.
 */
#pragma once
#include <stddef.h>
#include <stdint.h>

static uint16_t tl_upper_ascii(uint16_t c) {
    return c>='a' && c<='z' ? (uint16_t)(c-('a'-'A')) : c;
}

static int tl_name_is(const uint16_t *p,size_t n,const char *expected) {
    for(size_t i=0;i<n;i++)
        if(!expected[i] || tl_upper_ascii(p[i])!=(uint16_t)expected[i]) return 0;
    return expected[n]==0;
}

static int tl_reserved(const uint16_t *p,size_t n) {
    size_t i=0;
    while(i<n && p[i]!='.') i++;
    while(i && p[i-1]==' ') i--;
    if(tl_name_is(p,i,"CON") || tl_name_is(p,i,"PRN") || tl_name_is(p,i,"AUX") ||
       tl_name_is(p,i,"NUL") || tl_name_is(p,i,"CONIN$") || tl_name_is(p,i,"CONOUT$") ||
       tl_name_is(p,i,"CLOCK$")) return 1;
    if(i==4 && (tl_name_is(p,3,"COM") || tl_name_is(p,3,"LPT"))) {
        uint16_t c=p[3];
        return (c>='0' && c<='9') || c==0xb9 || c==0xb2 || c==0xb3;
    }
    return 0;
}

static int tl_component(const uint16_t *p,size_t n) {
    if(!p || !n || n>255 || p[n-1]=='.' || p[n-1]==' ' || tl_reserved(p,n)) return 0;
    for(size_t i=0;i<n;i++) {
        uint16_t c=p[i];
        if(c<32 || (c>=0x7f && c<=0x9f) || c=='\\' || c=='/' || c==':' || c=='"' ||
           c=='*' || c=='?' || c=='<' || c=='>' || c=='|') return 0;
        if((c>=0x202a && c<=0x202e) || (c>=0x2066 && c<=0x2069) ||
           c==0x061c || c==0x200e || c==0x200f || c==0x2028 || c==0x2029) return 0;
        if(c>=0xd800 && c<=0xdbff) {
            if(++i>=n || p[i]<0xdc00 || p[i]>0xdfff) return 0;
        } else if(c>=0xdc00 && c<=0xdfff) return 0;
    }
    return 1;
}

/* Explicit number of code units, not including a terminating NUL. No local
 * probes of UNC, device namespaces, relative paths or alternate streams. */
static int tl_drive_path(const uint16_t *p,size_t n) {
    if(!p || n<4 || n>=32768 || tl_upper_ascii(p[0])<'A' || tl_upper_ascii(p[0])>'Z' ||
       p[1]!=':' || p[2]!='\\') return 0;
    size_t start=3;
    for(size_t i=start;i<=n;i++) {
        if(i==n || p[i]=='\\') {
            if(!tl_component(p+start,i-start)) return 0;
            start=i+1;
        }
    }
    return 1;
}

/* Only accept a single ordinary kernel disk-volume mapping. Reject older
 * mappings still present in the DOS device list too. A positive result is
 * not a guarantee about the physical backing of the disk. */
static int tl_disk_mapping(const uint16_t *p,size_t capacity) {
    static const char prefix[]="\\Device\\HarddiskVolume";
    size_t i=sizeof(prefix)-1;
    if(!p || capacity<i+3 || capacity>32768) return 0;
    for(size_t k=0;k<i;k++) if(p[k]!=(uint16_t)prefix[k]) return 0;
    if(p[i]<'1' || p[i]>'9') return 0;
    while(i<capacity && p[i]>='0' && p[i]<='9') i++;
    return i+2==capacity && !p[i] && !p[i+1];
}
