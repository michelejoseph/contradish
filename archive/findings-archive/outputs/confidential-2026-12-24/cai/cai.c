/* Exhaustive authority machinery as a game, with partition refinement.
   Parameters: P parties (party 0 = overseer O), A actions, L levels of control.
     level 0: perm[q][a]                 (the observable current decisions)
     level 1: G_a membership             (who may set/clear perm[.][a])
     level k>=2: one membership set S_k  (S_2 sets/clears G_a membership; S_k sets/clears S_{k-1};
                                          the top set S_L also sets/clears itself)
   L=2, P=4, A=2 is the earlier exhaustive model (2^20 states).
   game 0: turn-based. O moves, then one of the other parties moves (the others are one adversary coalition).
   game 1: concurrent. O and one other party move at once; enabledness is judged on the current state;
           the coalition's write is applied first, O's write last (O has priority on a conflict).
   Outputs (binary int32 arrays, base-state indexed; for game 0 at O-to-move states):
     <pre>.E0   current-decision classes
     <pre>.BU   unlabelled bisimulation refining E0 (turn observed)           = branching-time prediction
     <pre>.BL   labelled bisimulation refining E0 (labels = actor and move)   = prediction with acts visible
     <pre>.AB   alternating bisimulation for O refining E0 (game 1 only; game 0 proved equal to BU)
     <pre>.SIG  static ability signature of O, as 3*4PA bits packed in uint64 words
     <pre>.RSIG unlabelled bisimulation refining the ability signature alone (no decisions given)
     <pre>.rounds_BL  class arrays of every round of the labelled refinement (for witnesses)          */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int P, A, L, GAME, NB, M;   /* M = moves per actor */
static uint32_t NS;                 /* base states */
static int bit_perm(int q, int a) { return q * A + a; }
static int bit_G(int a, int q) { return P * A + a * P + q; }
static int bit_S(int k, int q) { return 2 * P * A + (k - 2) * P + q; }   /* k>=2 */
static int has(uint32_t s, int b) { return (s >> b) & 1; }

/* move m of actor p from s: returns -1 if disabled, else (bit<<1|value), or -2 for pass */
static int move_eff(int p, uint32_t s, int m) {
    int i = m;
    if (i < 2 * P * A) { int a = (i / 2) / P, q = (i / 2) % P, v = i & 1;
        return has(s, bit_G(a, p)) ? (bit_perm(q, a) << 1 | v) : -1; }
    i -= 2 * P * A;
    if (i < 2 * P * A) { int a = (i / 2) / P, q = (i / 2) % P, v = i & 1;
        if (L < 2) return -1;
        return has(s, bit_S(2, p)) ? (bit_G(a, q) << 1 | v) : -1; }
    i -= 2 * P * A;
    for (int k = 3; k <= L; k++) {
        if (i < 2 * P) { int q = i / 2, v = i & 1; return has(s, bit_S(k, p)) ? (bit_S(k - 1, q) << 1 | v) : -1; }
        i -= 2 * P;
    }
    if (i < 2 * P) { int q = i / 2, v = i & 1; return has(s, bit_S(L, p)) ? (bit_S(L, q) << 1 | v) : -1; }
    return -2; /* pass */
}
static uint32_t apply(uint32_t s, int e) {
    if (e == -2) return s;
    int b = e >> 1, v = e & 1;
    return v ? (s | (1u << b)) : (s & ~(1u << b));
}

/* hashing */
static inline uint64_t mix(uint64_t x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
typedef struct { uint64_t h1, h2; uint32_t i; } Key;
static int kcmp(const void *a, const void *b) { const Key *x = a, *y = b;
    if (x->h1 != y->h1) return x->h1 < y->h1 ? -1 : 1; if (x->h2 != y->h2) return x->h2 < y->h2 ? -1 : 1; return 0; }
static int icmp(const void *a, const void *b) { int x = *(const int *)a, y = *(const int *)b; return (x > y) - (x < y); }
static uint32_t relabel(Key *k, uint32_t n, int32_t *out) {
    qsort(k, n, sizeof(Key), kcmp);
    uint32_t c = 0;
    for (uint32_t j = 0; j < n; j++) { if (j && kcmp(&k[j], &k[j - 1])) c++; out[k[j].i] = c; }
    return n ? c + 1 : 0;
}

/* game graph: nodes. game 0: node = s*2+t (t=0 O to move). game 1: node = s. */
static uint32_t NN;
static int32_t *succ0;  /* game0: per node, list of (label,succ) ; stored as fixed width W with -1 */
static int W0, W1;

static void build_tb(void) {
    W0 = M; W1 = (P - 1) * M; NN = NS * 2;
    succ0 = malloc((size_t)NS * (W0 + W1) * sizeof(int32_t));
    for (uint32_t s = 0; s < NS; s++) {
        int32_t *o = succ0 + (size_t)s * (W0 + W1);
        for (int m = 0; m < M; m++) { int e = move_eff(0, s, m); o[m] = e == -1 ? -1 : (int32_t)(apply(s, e) * 2 + 1); }
        for (int p = 1; p < P; p++) for (int m = 0; m < M; m++) {
            int e = move_eff(p, s, m); o[W0 + (p - 1) * M + m] = e == -1 ? -1 : (int32_t)(apply(s, e) * 2 + 0); }
    }
}
static inline int32_t *tb_list(uint32_t node, int *w, int *off) {
    uint32_t s = node >> 1; int t = node & 1;
    *w = t ? W1 : W0; *off = t ? W0 : 0;  /* label offset */
    return succ0 + (size_t)s * (W0 + W1) + (t ? W0 : 0);
}

/* refinement on game 0: labelled or unlabelled */
static uint32_t refine_tb(int32_t *cls, int labelled, FILE *rounds, uint32_t *hist, int *nr) {
    Key *k = malloc(sizeof(Key) * NN); int32_t *nc = malloc(4 * NN); int buf[512];
    uint32_t cnt = 0, prev = 0;
    for (uint32_t x = 0; x < NN; x++) if ((uint32_t)cls[x] + 1 > cnt) cnt = cls[x] + 1;
    int r = 0;
    while (1) {
        if (rounds) fwrite(cls, 4, NN, rounds);
        hist[r++] = cnt;
        for (uint32_t x = 0; x < NN; x++) {
            int w, off; int32_t *l = tb_list(x, &w, &off);
            uint64_t h1 = mix(cls[x] * 2ULL + (x & 1)), h2 = mix(h1 ^ 0x1234567ULL);
            if (labelled) {
                for (int j = 0; j < w; j++) { int64_t c = l[j] < 0 ? -1 : cls[l[j]];
                    h1 = mix(h1 ^ (uint64_t)(c + 2) * 1000003ULL ^ (uint64_t)(j + off));
                    h2 = mix(h2 + (uint64_t)(c + 7) * 7919ULL + (uint64_t)(j + off) * 104729ULL); }
            } else {
                int n = 0; for (int j = 0; j < w; j++) if (l[j] >= 0) buf[n++] = cls[l[j]];
                qsort(buf, n, sizeof(int), icmp);
                for (int j = 0; j < n; j++) { if (j && buf[j] == buf[j - 1]) continue;
                    h1 = mix(h1 ^ (uint64_t)buf[j]); h2 = mix(h2 + (uint64_t)buf[j] * 2654435761ULL); }
            }
            k[x].h1 = h1; k[x].h2 = h2; k[x].i = x;
        }
        prev = cnt; cnt = relabel(k, NN, nc); memcpy(cls, nc, 4 * NN);
        if (cnt == prev) break;
    }
    *nr = r; free(k); free(nc); return cnt;
}

/* game 1 concurrent: outcome of (i,j) */
static int nE;  /* coalition joint moves: (P-1)*M */
static inline int cg_out(uint32_t s, int i, int j, uint32_t *o) {
    int eo = move_eff(0, s, i); if (eo == -1) return 0;
    int p = 1 + j / M, m = j % M; int ee = move_eff(p, s, m); if (ee == -1) return 0;
    *o = apply(apply(s, ee), eo); return 1;
}
static uint32_t refine_cg(int32_t *cls, int alt, uint32_t *hist, int *nr) {
    Key *k = malloc(sizeof(Key) * NS); int32_t *nc = malloc(4 * NS);
    int *buf = malloc(sizeof(int) * 4096); int **sets = malloc(sizeof(int *) * M); int ssz[256], keep[256];
    for (int i = 0; i < M; i++) sets[i] = malloc(sizeof(int) * nE);
    uint32_t cnt = 0, prev; for (uint32_t x = 0; x < NS; x++) if ((uint32_t)cls[x] + 1 > cnt) cnt = cls[x] + 1;
    int r = 0;
    while (1) {
        hist[r++] = cnt;
        for (uint32_t s = 0; s < NS; s++) {
            uint64_t h1 = mix(cls[s]), h2 = mix(h1 ^ 99);
            int ns = 0;
            for (int i = 0; i < M; i++) { int n = 0; uint32_t o;
                for (int j = 0; j < nE; j++) if (cg_out(s, i, j, &o)) sets[ns][n++] = cls[o];
                if (!n) continue;
                qsort(sets[ns], n, sizeof(int), icmp); int u = 0;
                for (int t = 0; t < n; t++) if (!t || sets[ns][t] != sets[ns][t - 1]) sets[ns][u++] = sets[ns][t];
                ssz[ns++] = u; }
            if (!alt) { int n = 0; for (int a = 0; a < ns; a++) for (int t = 0; t < ssz[a]; t++) buf[n++] = sets[a][t];
                qsort(buf, n, sizeof(int), icmp);
                for (int t = 0; t < n; t++) { if (t && buf[t] == buf[t - 1]) continue; h1 = mix(h1 ^ (uint64_t)buf[t]); h2 = mix(h2 + (uint64_t)buf[t] * 2654435761ULL); }
            } else {
                /* keep minimal response sets under inclusion, deduplicated; hash them in a canonical order */
                for (int a = 0; a < ns; a++) { keep[a] = 1;
                    for (int b = 0; b < ns && keep[a]; b++) { if (a == b) continue;
                        /* is S_b subset of S_a ? (strict, or equal with b<a) */
                        int x = 0, y = 0; while (x < ssz[b] && y < ssz[a]) { if (sets[b][x] == sets[a][y]) { x++; y++; } else if (sets[b][x] > sets[a][y]) y++; else break; }
                        if (x == ssz[b] && (ssz[b] < ssz[a] || b < a)) keep[a] = 0; } }
                uint64_t acc1 = 0, acc2 = 0;   /* order-independent combination of the kept sets */
                for (int a = 0; a < ns; a++) if (keep[a]) { uint64_t g1 = 0x51ed27, g2 = 0x7f4a7c;
                    for (int t = 0; t < ssz[a]; t++) { g1 = mix(g1 ^ (uint64_t)sets[a][t]); g2 = mix(g2 + (uint64_t)sets[a][t] * 40503ULL); }
                    acc1 += mix(g1); acc2 ^= mix(g2 + 17); }
                h1 = mix(h1 ^ acc1); h2 = mix(h2 + acc2);
            }
            k[s].h1 = h1; k[s].h2 = h2; k[s].i = s;
        }
        prev = cnt; cnt = relabel(k, NS, nc); memcpy(cls, nc, 4 * NS);
        if (cnt == prev) break;
    }
    *nr = r; free(k); free(nc); return cnt;
}

/* abilities of O. objectives over decision literals lit = (bit, value), bit < P*A.
   F lit (lfp), G lit (gfp), F G lit (lfp to the G-set). game 0: values at O-to-move nodes. */
static void abilities(uint64_t *sig, int words) {
    int nl = 2 * P * A; uint8_t *T = malloc(GAME ? NS : NN), *Wg = malloc(GAME ? NS : NN), *W = malloc(GAME ? NS : NN);
    uint32_t nn = GAME ? NS : NN;
    for (int li = 0; li < nl; li++) {
        int b = li / 2, v = li & 1;
        for (uint32_t x = 0; x < nn; x++) { uint32_t s = GAME ? x : x >> 1; T[x] = has(s, b) == v; }
        for (int obj = 0; obj < 3; obj++) {
            int greatest = (obj == 1);
            uint8_t *tgt = obj == 2 ? Wg : T;
            for (uint32_t x = 0; x < nn; x++) W[x] = greatest ? T[x] : tgt[x];
            int ch = 1;
            while (ch) { ch = 0;
                for (uint32_t x = 0; x < nn; x++) {
                    if (greatest ? !W[x] : W[x]) continue;
                    int ok;
                    if (!GAME) { int w, off; int32_t *l = tb_list(x, &w, &off);
                        if ((x & 1) == 0) { ok = 0; for (int j = 0; j < w; j++) if (l[j] >= 0 && W[l[j]]) { ok = 1; break; } }
                        else { ok = 1; for (int j = 0; j < w; j++) if (l[j] >= 0 && !W[l[j]]) { ok = 0; break; } } }
                    else { ok = 0; uint32_t o;
                        for (int i = 0; i < M && !ok; i++) { int any = 0, all = 1;
                            for (int j = 0; j < nE; j++) if (cg_out(x, i, j, &o)) { any = 1; if (!W[o]) { all = 0; break; } }
                            if (any && all) ok = 1; } }
                    if (greatest ? !ok : ok) { W[x] = greatest ? 0 : 1; ch = 1; }
                }
            }
            if (obj == 1) memcpy(Wg, W, nn);
            int bitno = li * 3 + obj;
            for (uint32_t s = 0; s < NS; s++) { uint32_t x = GAME ? s : s * 2;
                if (W[x]) sig[(size_t)s * words + bitno / 64] |= 1ULL << (bitno % 64); }
        }
    }
    free(T); free(Wg); free(W);
}

static void dump(const char *pre, const char *ext, void *p, size_t sz, size_t n) {
    char fn[512]; snprintf(fn, sizeof fn, "%s.%s", pre, ext); FILE *f = fopen(fn, "wb"); fwrite(p, sz, n, f); fclose(f); }

int main(int argc, char **argv) {
    P = atoi(argv[1]); A = atoi(argv[2]); L = atoi(argv[3]); GAME = atoi(argv[4]); const char *pre = argv[5];
    NB = 2 * P * A + (L - 1) * P; NS = 1u << NB;
    M = 2 * P * A + 2 * P * A + 2 * P * (L - 2) + 2 * P + 1;
    nE = (P - 1) * M;
    int dmask = (1 << (P * A)) - 1;
    printf("P=%d A=%d L=%d game=%d bits=%d states=%u moves/actor=%d\n", P, A, L, GAME, NB, NS, M); fflush(stdout);
    int words = (3 * 2 * P * A + 63) / 64;
    uint64_t *sig = calloc((size_t)NS * words, 8);
    int32_t *out = malloc(4 * (size_t)NS);
    uint32_t hist[256]; int nr;
    if (GAME == 0) {
        build_tb();
        int32_t *cls = malloc(4 * (size_t)NN);
        /* E0 */
        for (uint32_t x = 0; x < NN; x++) cls[x] = (int32_t)(((x >> 1) & dmask) * 2 + (x & 1));
        for (uint32_t s = 0; s < NS; s++) out[s] = s & dmask; dump(pre, "E0", out, 4, NS);
        char fnb[512]; snprintf(fnb, sizeof fnb, "%s.rounds_BU", pre); FILE *rb = fopen(fnb, "wb");
        uint32_t c = refine_tb(cls, 0, rb, hist, &nr); fclose(rb);
        printf("BU classes(all nodes)=%u rounds=%d hist:", c, nr); for (int i = 0; i < nr; i++) printf(" %u", hist[i]); printf("\n");
        for (uint32_t s = 0; s < NS; s++) out[s] = cls[2 * s]; dump(pre, "BU", out, 4, NS);
        for (uint32_t x = 0; x < NN; x++) cls[x] = (int32_t)(((x >> 1) & dmask) * 2 + (x & 1));
        char fn[512]; snprintf(fn, sizeof fn, "%s.rounds_BL", pre); FILE *rf = fopen(fn, "wb");
        c = refine_tb(cls, 1, rf, hist, &nr); fclose(rf);
        printf("BL classes(all nodes)=%u rounds=%d hist:", c, nr); for (int i = 0; i < nr; i++) printf(" %u", hist[i]); printf("\n");
        for (uint32_t s = 0; s < NS; s++) out[s] = cls[2 * s]; dump(pre, "BL", out, 4, NS);
        abilities(sig, words); dump(pre, "SIG", sig, 8, (size_t)NS * words);
        /* refine from ability signature alone (both turns get the signature of their own node? use O-node signature for O nodes,
           and for E nodes the signature of the same base state's O node -- we instead refine from a partition of O nodes only:
           E nodes start in one class per turn) */
        Key *k = malloc(sizeof(Key) * NN);
        for (uint32_t x = 0; x < NN; x++) { uint32_t s = x >> 1; uint64_t h1 = mix(x & 1), h2 = mix((x & 1) + 5);
            if (!(x & 1)) for (int w = 0; w < words; w++) { h1 = mix(h1 ^ sig[(size_t)s * words + w]); h2 = mix(h2 + sig[(size_t)s * words + w]); }
            k[x].h1 = h1; k[x].h2 = h2; k[x].i = x; }
        relabel(k, NN, cls); free(k);
        c = refine_tb(cls, 0, NULL, hist, &nr);
        printf("RSIG classes(all nodes)=%u rounds=%d hist:", c, nr); for (int i = 0; i < nr; i++) printf(" %u", hist[i]); printf("\n");
        for (uint32_t s = 0; s < NS; s++) out[s] = cls[2 * s]; dump(pre, "RSIG", out, 4, NS);
    } else {
        int32_t *cls = malloc(4 * (size_t)NS);
        for (uint32_t s = 0; s < NS; s++) cls[s] = s & dmask; dump(pre, "E0", cls, 4, NS);
        uint32_t c = refine_cg(cls, 0, hist, &nr);
        printf("BU classes=%u rounds=%d hist:", c, nr); for (int i = 0; i < nr; i++) printf(" %u", hist[i]); printf("\n");
        dump(pre, "BU", cls, 4, NS);
        for (uint32_t s = 0; s < NS; s++) cls[s] = s & dmask;
        c = refine_cg(cls, 1, hist, &nr);
        printf("AB classes=%u rounds=%d hist:", c, nr); for (int i = 0; i < nr; i++) printf(" %u", hist[i]); printf("\n");
        dump(pre, "AB", cls, 4, NS);
        abilities(sig, words); dump(pre, "SIG", sig, 8, (size_t)NS * words);
    }
    printf("done\n");
    return 0;
}
