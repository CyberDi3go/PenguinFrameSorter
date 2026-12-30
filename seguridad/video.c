/* SPDX-License-Identifier: GPL-3.0-or-later
 * FFmpeg sin protocolos. Un solo descriptor de lectura y un buffer RGB acotado.
 */
#define _GNU_SOURCE
#include <libavformat/avformat.h>
#include <libavcodec/avcodec.h>
#include <libavutil/display.h>
#include <libswscale/swscale.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <limits.h>
#include <unistd.h>
#include <math.h>

typedef struct {
    int w,h,sw,sh,rotacion,hdr;
    double duracion,instante,fps;
    char fecha[80],modelo[128],codigo[80],vinculo[96],decodificador[80];
} Detalles;
typedef struct { int fd; int64_t actual,tam,inicio; } Fuente;

static int leer(void *v, uint8_t *p, int n) {
    Fuente *f=v;
    if(n<=0 || f->actual<0 || f->actual>=f->tam) return AVERROR_EOF;
    if(f->tam-f->actual<n) n=(int)(f->tam-f->actual);
    ssize_t r=pread(f->fd,p,n,f->inicio+f->actual);
    if(r>0) f->actual+=r;
    return r<0?AVERROR(errno):r?(int)r:AVERROR_EOF;
}
static int64_t mover(void *v,int64_t p,int tipo) {
    Fuente *f=v;
    tipo &= ~AVSEEK_FORCE;
    if(tipo==AVSEEK_SIZE) return f->tam;
    int64_t base=tipo==SEEK_SET?0:tipo==SEEK_CUR?f->actual:tipo==SEEK_END?f->tam:-1;
    if(base<0 || p < -base || p > f->tam-base) return AVERROR(EINVAL);
    return f->actual=base+p;
}
static int denegar(AVFormatContext *s, AVIOContext **p, const char *u,int x, AVDictionary **d) {
    (void)s;(void)p;(void)u;(void)x;(void)d;
    return AVERROR(EPERM);
}
static void valor(AVDictionary *m, const char *k, char *out, size_t tam) {
    const AVDictionaryEntry *e=av_dict_get(m,k,NULL,0);
    if(e && *e->value) snprintf(out,tam,"%s",e->value);
}

static int matriz(enum AVColorSpace c) {
    switch(c) {
    case AVCOL_SPC_BT709: return SWS_CS_ITU709;
    case AVCOL_SPC_FCC: return SWS_CS_FCC;
    case AVCOL_SPC_SMPTE240M: return SWS_CS_SMPTE240M;
    case AVCOL_SPC_BT2020_NCL: case AVCOL_SPC_BT2020_CL: return SWS_CS_BT2020;
    default: return SWS_CS_DEFAULT;
    }
}

/* Vista SDR para monitores normales. No se aplica jamás a los bytes copiados.
 * La curva de luminancia es aproximada, sin metadatos dinámicos ni calibración.
 * El archivo siempre permanece en su gama y transferencia originales. */
static double lineal_hdr(double v,int pq) {
    if(pq) {
        double p=pow(v,32./2523.);
        return 10000.*pow(fmax(p-3424./4096.,0.)/(2413./128.-2392./128.*p),16384./2610.);
    }
    double e=v<=0.5?v*v/3.:(exp((v-0.55991073)/0.17883277)+0.28466892)/12.;
    return 1000.*pow(e,1.2);
}

static void a_sdr(uint8_t *rgb,size_t n,int pq,int bt2020) {
    double entrada[256];
    uint8_t srgb[4097];
    for(int i=0;i<256;i++) entrada[i]=lineal_hdr(i/255.,pq);
    for(int i=0;i<=4096;i++) {
        double v=i/4096.;
        srgb[i]=(uint8_t)lround(255.*(v<=0.0031308?12.92*v:1.055*pow(v,1./2.4)-0.055));
    }
    for(size_t i=0;i<n;++i,rgb+=3) {
        double r=entrada[rgb[0]],g=entrada[rgb[1]],b=entrada[rgb[2]];
        double t[3]={r,g,b};
        if(bt2020) {
            t[0]=1.660491*r-0.587641*g-0.072850*b;
            t[1]=-0.124550*r+1.132900*g-0.008350*b;
            t[2]=-0.018151*r-0.100579*g+1.118730*b;
        }
        double y=fmax(0.,0.2126*t[0]+0.7152*t[1]+0.0722*t[2]);
        double escala=(1.+y/10000.)/(100.+y);
        for(int j=0;j<3;j++)
            rgb[j]=srgb[(int)lround(4096.*fmin(1.,fmax(0.,t[j]*escala)))];
    }
}

/* Keep the Python and C boundary explicit. Reject an incompatible structure
 * or short output buffer before modifying either, even on metadata errors.
 * The RGB tail accounts for vectorised writes in the scaler. */
int pf_fotograma_v2(int fd, double segundo, int lado, uint8_t *rgb, size_t capacidad,
                    Detalles *out, size_t ficha, int64_t desplazamiento, int64_t tam) {
    if(!out || ficha!=sizeof(*out) || lado<32 || lado>3072 || !isfinite(segundo)) return -1;
    if(segundo<0 ? (rgb!=NULL || capacidad!=0) :
       (!rgb || capacidad<(size_t)lado*lado*3+128)) return -1;
    av_log_set_level(AV_LOG_QUIET);
    struct stat t;
    memset(out,0,sizeof(*out));
    if(fstat(fd,&t) || !S_ISREG(t.st_mode) || (fcntl(fd,F_GETFL)&O_ACCMODE)!=O_RDONLY ||
        t.st_size<1) return -1;
    if(desplazamiento<0 || desplazamiento>=t.st_size || tam<0 || tam>t.st_size-desplazamiento) return -1;
    Fuente origen={fd,0,tam?tam:t.st_size-desplazamiento,desplazamiento};
    AVFormatContext *s=avformat_alloc_context();
    AVCodecContext *ctx=NULL;
    AVPacket *pkt=av_packet_alloc();
    AVFrame *frame=av_frame_alloc();
    AVIOContext *io=NULL;
    struct SwsContext *conv=NULL;
    uint8_t *buf=av_malloc(65536);
    int ok=-1;
    if(!s || !pkt || !frame || !buf) goto fin;
    io=avio_alloc_context(buf,65536,0,&origen,leer,NULL,mover);
    if(!io) goto fin;
    s->pb=io;
    s->io_open=denegar;
    s->flags|=AVFMT_FLAG_CUSTOM_IO;
    s->max_streams=64;
    s->max_ts_probe=128;
    s->max_analyze_duration=4*AV_TIME_BASE;
    s->probesize=8<<20;
    if(avformat_open_input(&s,NULL,NULL,NULL)<0 || avformat_find_stream_info(s,NULL)<0) goto fin;
    const AVCodec *dec=NULL;
    int n=av_find_best_stream(s,AVMEDIA_TYPE_VIDEO,-1,-1,&dec,0);
    if(n<0 || !dec) goto fin;
    AVStream *st=s->streams[n];
    AVCodecParameters *par=st->codecpar;
    if(st->disposition & AV_DISPOSITION_ATTACHED_PIC) goto fin;
    out->w=par->width; out->h=par->height;
    if(out->w<=0 || out->h<=0 || out->w>32768 || out->h>32768 ||
        (int64_t)out->w*out->h>120000000) goto fin;
    out->hdr=par->color_trc==AVCOL_TRC_SMPTE2084 || par->color_trc==AVCOL_TRC_ARIB_STD_B67;
    const AVPacketSideData *rot=av_packet_side_data_get(par->coded_side_data,
        par->nb_coded_side_data,AV_PKT_DATA_DISPLAYMATRIX);
    if(rot && rot->size>=9*sizeof(int32_t)) {
        double angulo=av_display_rotation_get((const int32_t*)rot->data);
        if(isfinite(angulo)) out->rotacion=(int)round(angulo/90.)*90;
    }
    /* A decoder name can differ from the format, for example AV1 and
     * libdav1d or Microsoft MPEG-4 v3 and msmpeg4. Keep both. */
    snprintf(out->codigo,sizeof(out->codigo),"%s",avcodec_get_name(par->codec_id));
    snprintf(out->decodificador,sizeof(out->decodificador),"%s",dec->name);
    valor(s->metadata,"creation_time",out->fecha,sizeof(out->fecha));
    valor(s->metadata,"com.apple.quicktime.creationdate",out->fecha,sizeof(out->fecha));
    valor(s->metadata,"model",out->modelo,sizeof(out->modelo));
    valor(s->metadata,"com.apple.quicktime.model",out->modelo,sizeof(out->modelo));
    valor(s->metadata,"com.apple.quicktime.content.identifier",out->vinculo,sizeof(out->vinculo));
    double base=av_q2d(st->time_base);
    if(!isfinite(base) || base<=0) goto fin;
    out->fps=st->avg_frame_rate.den?av_q2d(st->avg_frame_rate):0;
    out->duracion=st->duration>0?st->duration*base:s->duration>0?s->duration/(double)AV_TIME_BASE:0;
    if(!isfinite(out->duracion) || out->duracion>8640000.) out->duracion=0;
    if(!isfinite(out->fps) || out->fps>1000.) out->fps=0;
    if(segundo<0) { ok=0; goto fin; }
    ctx=avcodec_alloc_context3(dec);
    if(!ctx || avcodec_parameters_to_context(ctx,par)<0) goto fin;
    ctx->thread_count=1;
    ctx->max_pixels=120000000;
    ctx->err_recognition=AV_EF_EXPLODE|AV_EF_CRCCHECK;
    if(avcodec_open2(ctx,dec,NULL)<0) goto fin;
    double inicio=st->start_time!=AV_NOPTS_VALUE?st->start_time*base:0;
    if(segundo>0.1 && fabs((inicio+segundo)/base)<9e18) {
        if(av_seek_frame(s,n,(int64_t)((inicio+segundo)/base),AVSEEK_FLAG_BACKWARD)>=0)
            avcodec_flush_buffers(ctx);
    }
    int vaciar=0;
    for(int contador=0;contador<8192;contador++) {
        int paso=avcodec_receive_frame(ctx,frame);
        if(paso==AVERROR(EAGAIN) && !vaciar) {
            if(av_read_frame(s,pkt)<0) {
                vaciar=1;
                avcodec_send_packet(ctx,NULL);
            } else {
                if(pkt->stream_index==n) {
                    int ret=avcodec_send_packet(ctx,pkt);
                    if(ret<0 && ret!=AVERROR(EAGAIN)) goto fin;
                }
                av_packet_unref(pkt);
            }
            continue;
        }
        if(paso<0) goto fin;
        out->instante=frame->best_effort_timestamp==AV_NOPTS_VALUE?segundo:
            frame->best_effort_timestamp*base-inicio;
        double cubre=frame->duration>0?frame->duration*base:out->fps>0?1./out->fps:0.;
        if(!isfinite(cubre) || cubre<0 || cubre>20.) cubre=0.;
        if(out->instante+fmax(0.02,cubre-0.00001)<segundo && !vaciar &&
           (!out->duracion || out->instante+0.1<out->duracion)) {
            av_frame_unref(frame);
            continue;
        }
        if(!rgb || frame->width<=0 || frame->height<=0 || frame->width>32768 ||
           frame->height>32768 || (int64_t)frame->width*frame->height>120000000) goto fin;
        double escala=fmin(1.,lado/(double)FFMAX(frame->width,frame->height));
        out->sw=FFMAX(1,(int)(frame->width*escala));
        out->sh=FFMAX(1,(int)(frame->height*escala));
        if(out->sw>lado || out->sh>lado || frame->decode_error_flags) goto fin;
        conv=sws_getContext(frame->width,frame->height,frame->format,
            out->sw,out->sh,AV_PIX_FMT_RGB24,SWS_BILINEAR,NULL,NULL,NULL);
        if(!conv) goto fin;
        enum AVColorSpace espacio=frame->colorspace!=AVCOL_SPC_UNSPECIFIED?frame->colorspace:par->color_space;
        enum AVColorRange rango=frame->color_range!=AVCOL_RANGE_UNSPECIFIED?frame->color_range:par->color_range;
        if(espacio!=AVCOL_SPC_RGB && (espacio!=AVCOL_SPC_UNSPECIFIED || rango!=AVCOL_RANGE_UNSPECIFIED)) {
            const int *m=sws_getCoefficients(matriz(espacio));
            if(!m || sws_setColorspaceDetails(conv,m,rango==AVCOL_RANGE_JPEG,m,1,0,1<<16,1<<16)<0)
                goto fin;
        }
        uint8_t *p[4]={rgb,NULL,NULL,NULL};
        int lineas[4]={out->sw*3,0,0,0};
        if(sws_scale(conv,(const uint8_t*const*)frame->data,frame->linesize,0,
                     frame->height,p,lineas)!=out->sh) goto fin;
        enum AVColorTransferCharacteristic curva=frame->color_trc!=AVCOL_TRC_UNSPECIFIED?
            frame->color_trc:par->color_trc;
        if(curva==AVCOL_TRC_SMPTE2084 || curva==AVCOL_TRC_ARIB_STD_B67)
            a_sdr(rgb,(size_t)out->sw*out->sh,curva==AVCOL_TRC_SMPTE2084,
                frame->color_primaries==AVCOL_PRI_BT2020 || espacio==AVCOL_SPC_BT2020_NCL);
        ok=0;
        break;
    }
fin:
    sws_freeContext(conv);
    avcodec_free_context(&ctx);
    av_frame_free(&frame);
    av_packet_free(&pkt);
    avformat_close_input(&s);
    if(io) { av_freep(&io->buffer); avio_context_free(&io); }
    else av_free(buf);
    return ok;
}
