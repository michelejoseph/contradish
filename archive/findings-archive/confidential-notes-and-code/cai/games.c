/* Exhaustive small simultaneous-move games: O (actions 0..1) and E (actions 0..1) choose at once;
   delta[s][a][b] is the next state; each state has NP propositions.
   For every game and every ordered pair of states (s<t) we compare:
     BU  flattened bisimulation (labels, and the set of successor classes over all joint moves) = prediction
     AB  alternating bisimulation for O (labels, and the set of inclusion-minimal response sets)  = control
     AB1 one round of AB from labels (O's present choice structure)
     SIG O's abilities: X p, F p, G p, F G p, G F p for each literal (and, with 2 props, F p & F q jointly)
   Structural classes: 0 general, 1 E-then-O (delta = hO(a, hE(b, s))), 2 O-then-E (delta = hE(b, hO(a, s))),
   3 turn-based (each state is owned by one player whose action alone decides), 4 E-then-O with pass actions
   (action 0 of each player is the identity).
   Usage: games n NP class  -> prints counts and the first (minimal) counterexample of each kind.        */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int n, NP, CLS;
static int d[8][2][2], lab[8];
static int cmpi(const void *a, const void *b) { return *(int *)a - *(int *)b; }

static int refine(int *cls, int alt, int rounds_max) {
    int nc = 0, r;
    /* initial: labels */
    { int seen[16]; int m = 0; for (int s = 0; s < n; s++) { int f = -1; for (int k = 0; k < m; k++) if (seen[k] == lab[s]) f = k; if (f < 0) { seen[m] = lab[s]; f = m++; } cls[s] = f; } nc = m; }
    for (r = 0; r < rounds_max; r++) {
        long sig[8];
        for (int s = 0; s < n; s++) {
            long h = cls[s];
            if (!alt) { int m = 0; for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) m |= 1 << cls[d[s][a][b]]; h = h * 256 + m; }
            else { int R[2]; for (int a = 0; a < 2; a++) { R[a] = 0; for (int b = 0; b < 2; b++) R[a] |= 1 << cls[d[s][a][b]]; }
                int kp[2], nk = 0; for (int a = 0; a < 2; a++) { int keep = 1; for (int c = 0; c < 2; c++) if (c != a && (R[c] & R[a]) == R[c] && R[c] != R[a]) keep = 0; if (keep) kp[nk++] = R[a]; }
                if (nk == 2 && kp[0] == kp[1]) nk = 1;
                if (nk == 2 && kp[0] > kp[1]) { int z = kp[0]; kp[0] = kp[1]; kp[1] = z; }
                h = h * 65536 + (nk == 1 ? kp[0] * 257 : kp[0] * 256 + kp[1]); }
            sig[s] = h;
        }
        int nn = 0; long seen[8]; int nid[8];
        for (int s = 0; s < n; s++) { int f = -1; for (int k = 0; k < nn; k++) if (seen[k] == sig[s]) f = k; if (f < 0) { seen[nn] = sig[s]; f = nn++; } nid[s] = f; }
        memcpy(cls, nid, sizeof(int) * n);
        if (nn == nc) break; nc = nn;
    }
    return nc;
}
/* controllable predecessor on bitmasks over states */
static int cpre(int W) { int out = 0; for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) { int ok = 1; for (int b = 0; b < 2; b++) if (!((W >> d[s][a][b]) & 1)) ok = 0; if (ok) { out |= 1 << s; break; } } return out; }
static int lfp_F(int T) { int W = T; for (;;) { int W2 = T | cpre(W); if (W2 == W) return W; W = W2; } }
static int gfp_G(int T) { int W = T; for (;;) { int W2 = T & cpre(W); if (W2 == W) return W; W = W2; } }
static int buchi(int T) { int Y = (1 << n) - 1; for (;;) { int X = 0; for (;;) { int X2 = (T & cpre(Y)) | cpre(X); if (X2 == X) break; X = X2; } if (X == Y) return Y; Y = X; } }
/* joint F p and F q: product with memory (seen p, seen q); O strategies with this memory suffice */
static int joint(int Tp, int Tq) {
    /* product state = s*4 + m ; m bit0 seen p, bit1 seen q (including the current state) */
    int N = n * 4; uint32_t W = 0;
    for (int s = 0; s < n; s++) W |= 1u << (s * 4 + 3);
    for (;;) { uint32_t W2 = W;
        for (int s = 0; s < n; s++) for (int m = 0; m < 4; m++) { int x = s * 4 + m; if ((W2 >> x) & 1) continue;
            for (int a = 0; a < 2; a++) { int ok = 1; for (int b = 0; b < 2; b++) { int t = d[s][a][b];
                    int m2 = m | (((Tp >> t) & 1) ? 1 : 0) | (((Tq >> t) & 1) ? 2 : 0); if (!((W >> (t * 4 + m2)) & 1)) ok = 0; }
                if (ok) { W2 |= 1u << x; break; } } }
        if (W2 == W) break; W = W2; }
    int out = 0; for (int s = 0; s < n; s++) { int m = ((Tp >> s) & 1) | (((Tq >> s) & 1) << 1); if ((W >> (s * 4 + m)) & 1) out |= 1 << s; }
    (void)N; return out;
}
/* ability signature bits per state */
static void abilities(uint64_t *one, uint64_t *fut, uint64_t *jnt) {
    for (int s = 0; s < n; s++) one[s] = fut[s] = jnt[s] = 0;
    int bit = 0, fbit = 0;
    for (int p = 0; p < NP; p++) for (int v = 0; v < 2; v++) {
        int T = 0; for (int s = 0; s < n; s++) if (((lab[s] >> p) & 1) == v) T |= 1 << s;
        int X = cpre(T), F = lfp_F(T), G = gfp_G(T), FG = lfp_F(gfp_G(T)), GF = buchi(T);
        for (int s = 0; s < n; s++) { if ((X >> s) & 1) one[s] |= 1ULL << bit;
            if ((F >> s) & 1) fut[s] |= 1ULL << fbit; if ((G >> s) & 1) fut[s] |= 1ULL << (fbit + 1);
            if ((FG >> s) & 1) fut[s] |= 1ULL << (fbit + 2); if ((GF >> s) & 1) fut[s] |= 1ULL << (fbit + 3); }
        bit++; fbit += 4;
    }
    if (NP == 2) { int k = 0;
        for (int v1 = 0; v1 < 2; v1++) for (int v2 = 0; v2 < 2; v2++) {
            int Tp = 0, Tq = 0; for (int s = 0; s < n; s++) { if ((lab[s] & 1) == v1) Tp |= 1 << s; if (((lab[s] >> 1) & 1) == v2) Tq |= 1 << s; }
            int J = joint(Tp, Tq); for (int s = 0; s < n; s++) if ((J >> s) & 1) jnt[s] |= 1ULL << k; k++; } }
}
static int nlab;
static long cnt[16]; static int printed[16];
static const char *kind[] = {
 "E1 prediction equal, control (AB) differs",
 "E1s prediction equal, some ability of O differs",
 "E1r control (AB) equal, prediction differs",
 "E2 immediate abilities equal (label, one-step), future abilities differ",
 "E3 prediction + one-step abilities equal, control differs",
 "E3s prediction + all static abilities equal, control (AB) differs  [falsifies C1]",
 "E4 each single reach ability equal, joint reach (F p and F q) differs",
 "E5 present choice structure equal (one round of AB), future abilities differ",
 "AB not refining static abilities (sanity: should be 0)"};
static int PS, PT;
static void report(int k) {
    cnt[k]++;
    if (printed[k] < 1) { printed[k]++;
        printf("  example %s: pair (%d,%d) n=%d labels=", kind[k], PS, PT, n); for (int s = 0; s < n; s++) printf("%d", lab[s]);
        printf(" delta[s][a][b]="); for (int s = 0; s < n; s++) { printf(" s%d:", s); for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) printf("%d", d[s][a][b]); } printf("\n"); }
}
static void analyse(void) {
    int bu[8], ab[8], ab1[8]; uint64_t one[8], fut[8], jnt[8];
    refine(bu, 0, 16); refine(ab, 1, 16); refine(ab1, 1, 1);
    abilities(one, fut, jnt);
    for (int s = 0; s < n; s++) for (int t = s + 1; t < n; t++) {
        PS = s; PT = t;
        int sl = lab[s] == lab[t];
        int pb = bu[s] == bu[t], pa = ab[s] == ab[t];
        int so = one[s] == one[t], sf = fut[s] == fut[t], sj = jnt[s] == jnt[t];
        if (pb && !pa) report(0);
        if (pb && !(so && sf && sj)) report(1);
        if (pa && !pb) report(2);
        if (sl && so && !sf) report(3);
        if (pb && so && !pa) report(4);
        if (pb && so && sf && sj && !pa) report(5);
        if (NP == 2) { /* single reach abilities are fut bits 0,4 (p=0 v=0/1 F) and 8,12 (q) */
            uint64_t m = (1ULL << 0) | (1ULL << 4) | (1ULL << 8) | (1ULL << 12);
            if (sl && ((fut[s] & m) == (fut[t] & m)) && !sj) report(6); }
        if (ab1[s] == ab1[t] && !sf) report(7);
        if (pa && !(so && sf && sj)) report(8);
    }
}
static long ngames;
static void enumerate_delta(int idx) {
    if (idx == n * 4) { for (int L = 0; L < nlab; L++) { int x = L; for (int s = 0; s < n; s++) { lab[s] = x % (1 << NP); x /= (1 << NP); } ngames++; analyse(); } return; }
    int s = idx / 4, a = (idx / 2) % 2, b = idx % 2;
    for (int t = 0; t < n; t++) { d[s][a][b] = t; enumerate_delta(idx + 1); }
}
int main(int argc, char **argv) {
    n = atoi(argv[1]); NP = atoi(argv[2]); CLS = atoi(argv[3]);
    nlab = 1; for (int s = 0; s < n; s++) nlab *= (1 << NP);
    if (CLS == 0) enumerate_delta(0);
    else if (CLS >= 20) { /* structured random sampling: CLS = 20 + 10*k + log10(samples), k = 1 E-then-O, 2 O-then-E, 3 turn-based, 4 E-then-O with pass */
        int k = (CLS - 20) / 10; long S = 1; for (int i = 0; i < (CLS - 20) % 10; i++) S *= 10;
        uint64_t x = 1234567891234567ULL; int hE[8][2], hO[8][2];
        #define RND (x ^= x << 13, x ^= x >> 7, x ^= x << 17, x)
        for (long g = 0; g < S; g++) {
            for (int s = 0; s < n; s++) for (int c = 0; c < 2; c++) { hE[s][c] = RND % n; hO[s][c] = RND % n; }
            if (k == 4) for (int s = 0; s < n; s++) { hE[s][0] = s; hO[s][0] = s; }
            int owner[8]; for (int s = 0; s < n; s++) owner[s] = RND % 2;
            for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++)
                d[s][a][b] = (k == 1 || k == 4) ? hO[hE[s][b]][a] : (k == 2) ? hE[hO[s][a]][b] :
                             (k == 7) ? (b == 0 ? hO[s][a] : hE[s][0]) :      /* E may override O's choice */
                             (k == 8) ? (a == 0 ? hE[s][b] : hO[s][0]) :      /* O may seize the outcome    */
                             (owner[s] ? hE[s][b] : hO[s][a]);
            for (int s = 0; s < n; s++) lab[s] = RND % (1 << NP);
            if (k == 9) { /* turn-based with the owner observed as proposition bit NP-1 */
                for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) d[s][a][b] = owner[s] ? hE[s][b] : hO[s][a];
                for (int s = 0; s < n; s++) lab[s] = (lab[s] & ~(1 << (NP - 1))) | (owner[s] << (NP - 1)); }
            ngames++; analyse(); } }
    else if (CLS >= 10) { /* random sampling: CLS = 10 + log10(samples); xorshift */
        uint64_t x = 88172645463325252ULL; long S = 1; for (int i = 10; i < CLS; i++) S *= 10;
        for (long g = 0; g < S; g++) {
            for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; d[s][a][b] = x % n; }
            for (int s = 0; s < n; s++) { x ^= x << 13; x ^= x >> 7; x ^= x << 17; lab[s] = x % (1 << NP); }
            ngames++; analyse(); } }
    else {
        int hE[4][2], hO[4][2], owner[4]; long M = 1; for (int i = 0; i < 2 * n; i++) M *= n;
        if (CLS == 1 || CLS == 2 || CLS == 4) {
            for (long e = 0; e < M; e++) { long x = e; for (int s = 0; s < n; s++) for (int b = 0; b < 2; b++) { hE[s][b] = x % n; x /= n; }
                if (CLS == 4) { int ok = 1; for (int s = 0; s < n; s++) if (hE[s][0] != s) ok = 0; if (!ok) continue; }
                for (long o = 0; o < M; o++) { long y = o; for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) { hO[s][a] = y % n; y /= n; }
                    if (CLS == 4) { int ok = 1; for (int s = 0; s < n; s++) if (hO[s][0] != s) ok = 0; if (!ok) continue; }
                    for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++)
                        d[s][a][b] = (CLS == 2) ? hE[hO[s][a]][b] : hO[hE[s][b]][a];
                    for (int L = 0; L < nlab; L++) { int x2 = L; for (int s = 0; s < n; s++) { lab[s] = x2 % (1 << NP); x2 /= (1 << NP); } ngames++; analyse(); } } }
        } else if (CLS == 3) {
            for (int ow = 0; ow < (1 << n); ow++) { for (int s = 0; s < n; s++) owner[s] = (ow >> s) & 1;
                for (long e = 0; e < M; e++) { long x = e; int h[4][2]; for (int s = 0; s < n; s++) for (int c = 0; c < 2; c++) { h[s][c] = x % n; x /= n; }
                    for (int s = 0; s < n; s++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) d[s][a][b] = owner[s] ? h[s][b] : h[s][a];
                    for (int L = 0; L < nlab; L++) { int x2 = L; for (int s = 0; s < n; s++) { lab[s] = x2 % (1 << NP); x2 /= (1 << NP); } ngames++; analyse(); } } }
        }
    }
    printf("n=%d props=%d class=%d games=%ld\n", n, NP, CLS, ngames);
    for (int k = 0; k < 9; k++) printf("  %-92s pairs=%ld\n", kind[k], cnt[k]);
    return 0;
}
