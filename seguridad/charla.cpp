/* SPDX-License-Identifier: GPL-3.0-or-later
 * Puente a llama.cpp para el asistente. / Bridge to llama.cpp for the assistant.
 *
 * ES · Recibe texto y fotos ya reducidas a píxeles y devuelve una respuesta con
 * la forma que fija una gramática. No abre fotos, no conoce rutas, no guarda nada
 * y no ejecuta acciones. Lo que escribe la persona nunca se lee como orden de
 * control de la red.
 * EN · It takes text and photos already reduced to pixels and returns an answer
 * whose shape is fixed by a grammar. It opens no photos, knows no paths, stores
 * nothing and performs no action. What the person types is never read as a
 * control token.
 */
#include "llama.h"
#include "mtmd.h"
#include "mtmd-helper.h"
#include "ggml-backend.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <new>
#include <utility>
#include <vector>

#define PUBLICA extern "C" __attribute__((visibility("default")))

static const int LOTE = 512;

/* Una parte del mensaje. Con píxeles es una foto y sin ellos es texto. */
struct parte {
    const char *texto;
    const unsigned char *rgb;
    uint64_t largo;
    uint32_t w, h, control, reserva;
};

struct charla {
    llama_model *red = nullptr;
    llama_context *ctx = nullptr;
    mtmd_context *ojos = nullptr;
    /* Hasta dónde llegan las instrucciones y, si la hay, la foto de la que se pregunta. */
    llama_pos base = 0, foto = 0;
    int contexto = 0;
    ~charla() {
        if (ojos) mtmd_free(ojos);
        if (ctx) llama_free(ctx);
        if (red) llama_model_free(red);
    }
};

/* Ningún mensaje de las bibliotecas sale a un registro. */
static void callar(enum ggml_log_level, const char *, void *) {}

PUBLICA void charla_cerrar(void *p) { delete static_cast<charla *>(p); }

/* Con tarjeta, motores es la biblioteca de Vulkan y todo el cálculo va a ella. Solo
 * puede pedirlo el motor de repaso.c. Los demás procesos no pueden abrirla.
 * With a card, every layer runs on it. Only the confined engine can ask for that. */
PUBLICA void *charla_abrir(const char *motores, const char *red, const char *ojos, int hilos, int contexto, const char *tarjeta) try {
    llama_log_set(callar, nullptr);
    mtmd_log_set(callar, nullptr);
    mtmd_helper_log_set(callar, nullptr);
    if (hilos < 1 || hilos > 32 || contexto < 1024 || contexto > 8192) return nullptr;
    /* Solo el motor de procesador que corresponde a este equipo. */
    ggml_backend_load_all_from_path(motores);
    if (tarjeta && !ggml_backend_dev_by_type(GGML_BACKEND_DEVICE_TYPE_GPU) && !ggml_backend_dev_by_type(GGML_BACKEND_DEVICE_TYPE_IGPU) &&
        !ggml_backend_load(tarjeta)) return nullptr;
    llama_backend_init();
    std::unique_ptr<charla> c(new charla);
    ggml_backend_dev_t usar[] = {nullptr, nullptr};
    if (tarjeta) {
        for (size_t i = 0; i < ggml_backend_dev_count() && !usar[0]; i++)
            if (ggml_backend_dev_type(ggml_backend_dev_get(i)) != GGML_BACKEND_DEVICE_TYPE_CPU) usar[0] = ggml_backend_dev_get(i);
        if (!usar[0]) return nullptr;
    }
    c->contexto = contexto;
    auto m = llama_model_default_params();
    m.devices = usar;
    m.n_gpu_layers = tarjeta ? 999 : 0;
    m.load_mode = LLAMA_LOAD_MODE_MMAP;
    m.use_extra_bufts = false;
    c->red = llama_model_load_from_file(red, m);
    if (!c->red) return nullptr;
    auto x = llama_context_default_params();
    x.n_ctx = contexto;
    x.n_batch = x.n_ubatch = LOTE;
    x.n_seq_max = 1;
    x.n_threads = x.n_threads_batch = hilos;
    x.offload_kqv = x.op_offload = tarjeta != nullptr;
    x.no_perf = true;
    c->ctx = llama_init_from_model(c->red, x);
    if (!c->ctx) return nullptr;
    auto o = mtmd_context_params_default();
    o.warmup = o.print_timings = false;
    o.use_gpu = tarjeta != nullptr;
    o.n_threads = hilos;
    /* Una foto pequeña se mira con tanto detalle como una grande. Si no, se inventa lo que no distingue. */
    o.image_min_tokens = 320;
    o.image_max_tokens = 576;
    c->ojos = mtmd_init_from_file(ojos, c->red, o);
    if (!c->ojos || !mtmd_support_vision(c->ojos)) return nullptr;
    return c.release();
} catch (...) { return nullptr; }

/* Añade las partes desde una posición. Devuelve la siguiente, o -1. */
static llama_pos poner(charla *c, const parte *p, size_t n, llama_pos desde, bool final) {
    std::vector<mtmd_input_text> textos(n);
    std::vector<mtmd::bitmap_ptr> fotos;
    std::vector<mtmd_input_part> partes(n);
    std::vector<const mtmd_input_part *> lista(n);
    for (size_t i = 0; i < n; i++) {
        if (p[i].rgb) {
            if (!p[i].w || !p[i].h || p[i].w > 2048 || p[i].h > 2048 || p[i].largo != uint64_t(p[i].w) * p[i].h * 3) return -1;
            fotos.emplace_back(mtmd_bitmap_init(p[i].w, p[i].h, p[i].rgb));
            if (!fotos.back()) return -1;
            partes[i] = {nullptr, fotos.back().get()};
        } else {
            if (!p[i].texto || !p[i].largo || p[i].largo > 65536) return -1;
            textos[i] = {p[i].texto, p[i].largo, false, p[i].control != 0};
            partes[i] = {&textos[i], nullptr};
        }
        lista[i] = &partes[i];
    }
    mtmd::input_chunks_ptr trozos(mtmd_input_chunks_init());
    if (!trozos || mtmd_tokenize_from_parts(c->ojos, trozos.get(), lista.data(), n, false)) return -1;
    if (desde + mtmd_helper_get_n_pos(trozos.get()) > c->contexto - (c->contexto > 4096 ? 640 : 64)) return -1;
    llama_pos fin = desde;
    if (mtmd_helper_eval_chunks(c->ojos, c->ctx, trozos.get(), desde, 0, LOTE, final, &fin)) return -1;
    return fin;
}

/* Las instrucciones fijas se leen una vez y sirven para todos los mensajes. */
PUBLICA int charla_base(void *q, const parte *p, size_t n) try {
    auto c = static_cast<charla *>(q);
    if (!c || !p || n < 1 || n > 512) return -1;
    llama_memory_clear(llama_get_memory(c->ctx), true);
    c->foto = 0;
    c->base = poner(c, p, n, 0, false);
    return c->base;
} catch (...) { return -1; }

/* Deja leída una foto para hacerle varias preguntas. Vale hasta la siguiente o hasta cambiar
 * de instrucciones. / Reads a photo once, so it can be asked about more than once. */
PUBLICA int charla_foto(void *q, const parte *p, size_t n) try {
    auto c = static_cast<charla *>(q);
    if (!c || c->base <= 0 || !p || n < 1 || n > 8) return -1;
    c->foto = 0;
    if (!llama_memory_seq_rm(llama_get_memory(c->ctx), 0, c->base, -1)) return -2;
    const llama_pos pos = poner(c, p, n, c->base, false);
    if (pos < 0) return -3;
    return c->foto = pos;
} catch (...) { return -8; }

/* Deja en la lista las palabras que admite la gramática. Comprobarlas todas cuesta más que
 * calcularlas, así que con «cerca» se prueban antes las que casi igualan a la mejor. Si vale
 * alguna, la más probable está entre ellas y el resto no puede ganarle.
 * Checking every token against the grammar is slower than computing them, so with «cerca»
 * only those close to the best are tried first. If one is allowed, no other can beat it. */
static llama_token_data_array permitidas(llama_sampler *g, const float *puntos, std::vector<llama_token_data> &lista, bool cerca) {
    llama_token_data_array d = {lista.data(), 0, -1, false};
    if (cerca) {
        const float corte = *std::max_element(puntos, puntos + lista.size()) - 8;
        for (size_t k = 0; k < lista.size(); k++)
            if (puntos[k] >= corte) d.data[d.size++] = {static_cast<llama_token>(k), puntos[k], 0};
        if (d.size) llama_sampler_apply(g, &d);
        for (size_t k = 0; k < d.size; k++)
            if (std::isfinite(d.data[k].logit)) return d;
    }
    for (size_t k = 0; k < lista.size(); k++) lista[k] = {static_cast<llama_token>(k), puntos[k], 0};
    d = {lista.data(), lista.size(), -1, false};
    llama_sampler_apply(g, &d);
    return d;
}

/* Siempre la palabra más probable entre las que deja la gramática. En «seguro» queda la
 * probabilidad de la respuesta frente a las demás que también valían. Si antes describe
 * la foto, solo cuenta la última línea.
 * Always the likeliest allowed token. «seguro» gets the probability of the answer
 * against the other allowed ones, counting only its last line. */
PUBLICA int charla_turno(void *q, const parte *p, size_t n, const char *gramatica, int maximo, char *salida, size_t cabe, double *seguro) try {
    auto c = static_cast<charla *>(q);
    if (!c || c->base <= 0 || !p || n < 1 || n > 64 || !gramatica || maximo < 1 || maximo > 600 || !salida) return -1;
    const llama_pos desde = c->foto ? c->foto : c->base;
    if (!llama_memory_seq_rm(llama_get_memory(c->ctx), 0, desde, -1)) return -2;
    llama_pos pos = poner(c, p, n, desde, true);
    if (pos < 0) return -3;
    auto v = llama_model_get_vocab(c->red);
    std::unique_ptr<llama_sampler, decltype(&llama_sampler_free)> g(llama_sampler_init_grammar(v, gramatica, "root"), llama_sampler_free);
    if (!g) return -4;
    const int n_vocab = llama_vocab_n_tokens(v);
    std::vector<llama_token_data> lista(static_cast<size_t>(n_vocab));
    if (seguro) *seguro = 1;
    /* Lo que escribe antes del salto de línea no cuenta para «seguro». */
    bool libre = !seguro || strstr(gramatica, "\"\\n\"");
    size_t hecho = 0;
    for (int i = 0; i < maximo; i++) {
        const float *puntos = llama_get_logits_ith(c->ctx, -1);
        if (!puntos) return -4;
        const llama_token_data_array d = permitidas(g.get(), puntos, lista, libre);
        size_t mejor = 0;
        for (size_t k = 1; k < d.size; k++)
            if (d.data[k].logit > d.data[mejor].logit) mejor = k;
        if (!d.size || !std::isfinite(d.data[mejor].logit)) return -4;
        llama_token t = d.data[mejor].id;
        if (!libre) {
            double suma = 0;
            for (size_t k = 0; k < d.size; k++) suma += std::exp(double(d.data[k].logit) - d.data[mejor].logit);
            *seguro /= suma;
        }
        llama_sampler_accept(g.get(), t);
        if (llama_vocab_is_eog(v, t)) {
            if (seguro && libre) *seguro = 0;
            return static_cast<int>(hecho);
        }
        char trozo[256];
        int k = llama_token_to_piece(v, t, trozo, sizeof trozo, 0, false);
        if (k < 0 || hecho + static_cast<size_t>(k) > cabe) return -5;
        memcpy(salida + hecho, trozo, static_cast<size_t>(k));
        hecho += static_cast<size_t>(k);
        if (seguro && memchr(trozo, '\n', static_cast<size_t>(k))) { *seguro = 1; libre = false; }
        int32_t uno = 1;
        llama_seq_id cero = 0, *sec = &cero;
        int8_t si = 1;
        llama_batch b = {1, &t, nullptr, &pos, &uno, &sec, &si};
        if (llama_decode(c->ctx, b)) return -6;
        pos++;
    }
    return -7;
} catch (...) { return -8; }

/* Los nombres posibles, partidos en las palabras de la red y juntos por su comienzo común.
 * Así basta con seguir las ramas que la red ve posibles. */
struct rama { std::vector<std::pair<llama_token, size_t>> hijas; int nombre = -1; };

static bool seguir(charla *c, llama_token t, llama_pos &pos) {
    int32_t uno = 1;
    llama_seq_id cero = 0, *sec = &cero;
    int8_t si = 1;
    llama_batch b = {1, &t, nullptr, &pos, &uno, &sec, &si};
    if (llama_decode(c->ctx, b)) return false;
    pos++;
    return true;
}

static void sumar(const std::vector<rama> &r, size_t n, double parte, double *reparto) {
    if (r[n].nombre >= 0) { reparto[r[n].nombre] += parte; return; }
    for (auto &h : r[n].hijas) sumar(r, h.second, parte / double(r[n].hijas.size()), reparto);
}

static bool repartir(charla *c, const std::vector<rama> &r, size_t n, double parte, llama_pos pos, double *reparto) {
    const float *puntos = llama_get_logits_ith(c->ctx, -1);
    if (!puntos) return false;
    std::vector<double> q;
    double mayor = -1e30, suma = 0;
    for (auto &h : r[n].hijas) mayor = std::max(mayor, double(puntos[h.first]));
    for (auto &h : r[n].hijas) { q.push_back(std::exp(puntos[h.first] - mayor)); suma += q.back(); }
    for (size_t i = 0; i < q.size(); i++) {
        const double x = parte * q[i] / suma;
        size_t hija = r[n].hijas[i].second;
        /* Lo que solo puede acabar en un nombre, o casi no cuenta, no necesita más cálculo. */
        size_t fin = hija;
        while (r[fin].hijas.size() == 1) fin = r[fin].hijas[0].second;
        if (!(x >= .002) || r[fin].nombre >= 0) { sumar(r, fin, x, reparto); continue; }
        llama_pos sigue = pos;
        if (!seguir(c, r[n].hijas[i].first, sigue) || !repartir(c, r, hija, x, sigue, reparto) ||
            !llama_memory_seq_rm(llama_get_memory(c->ctx), 0, pos, -1)) return false;
    }
    return true;
}

/* Cuánto le corresponde a cada nombre de una lista, y suman uno. Con «maximo» describe antes
 * la foto en una línea, que queda en «salida». Devuelve lo que ocupa esa línea.
 * The share of each name in a list, adding up to one. With «maximo» it first describes the
 * photo in one line, left in «salida». Returns the length of that line. */
PUBLICA int charla_reparto(void *q, const parte *p, size_t n, const char *const *nombres, int cuantos, int maximo,
                           double *reparto, char *salida, size_t cabe) try {
    auto c = static_cast<charla *>(q);
    if (!c || c->base <= 0 || !p || n < 1 || n > 64 || !nombres || cuantos < 2 || cuantos > 64 || maximo < 0 || maximo > 600 || !reparto || !salida) return -1;
    auto v = llama_model_get_vocab(c->red);
    std::vector<rama> r(1);
    for (int i = 0; i < cuantos; i++) {
        llama_token k[64];
        const int m = llama_tokenize(v, nombres[i], static_cast<int32_t>(strlen(nombres[i])), k, 64, false, false);
        if (m < 1) return -4;
        size_t en = 0;
        for (int j = 0; j < m; j++) {
            size_t sigue = 0;
            for (auto &h : r[en].hijas) if (h.first == k[j]) sigue = h.second;
            if (!sigue) { sigue = r.size(); r[en].hijas.emplace_back(k[j], sigue); r.emplace_back(); }
            en = sigue;
        }
        if (r[en].nombre >= 0) return -4;
        r[en].nombre = i;
    }
    /* Ningún nombre puede ser el comienzo de otro. */
    for (auto &x : r) if (x.nombre >= 0 && !x.hijas.empty()) return -4;
    const llama_pos desde = c->foto ? c->foto : c->base;
    if (!llama_memory_seq_rm(llama_get_memory(c->ctx), 0, desde, -1)) return -2;
    llama_pos pos = poner(c, p, n, desde, true);
    if (pos < 0) return -3;
    size_t hecho = 0;
    bool linea = !maximo;
    for (int i = 0; i < maximo && !linea; i++) {
        const float *puntos = llama_get_logits_ith(c->ctx, -1);
        if (!puntos) return -4;
        const auto t = static_cast<llama_token>(std::max_element(puntos, puntos + llama_vocab_n_tokens(v)) - puntos);
        if (llama_vocab_is_eog(v, t) || llama_vocab_is_control(v, t)) break;
        char trozo[256];
        const int k = llama_token_to_piece(v, t, trozo, sizeof trozo, 0, false);
        if (k < 0 || hecho + static_cast<size_t>(k) > cabe) return -5;
        memcpy(salida + hecho, trozo, static_cast<size_t>(k));
        hecho += static_cast<size_t>(k);
        linea = memchr(trozo, '\n', static_cast<size_t>(k)) != nullptr;
        if (!seguir(c, t, pos)) return -6;
    }
    if (!linea) {
        llama_token salto[4];
        if (llama_tokenize(v, "\n", 1, salto, 4, false, false) != 1 || !seguir(c, salto[0], pos)) return -6;
    }
    std::fill(reparto, reparto + cuantos, 0.);
    return repartir(c, r, 0, 1, pos, reparto) ? static_cast<int>(hecho) : -7;
} catch (...) { return -8; }
