/* Rectangular adversary game for nested flag cells (NESTED.md section 3.6, RECTANGLE.md).
   States are Omega_0 x ... x Omega_{h-1}; every membership yes-set is a rectangle Q_0 x ... x Q_{h-1}.
   The adversary keeps a nonempty rectangle A = A_0 x ... x A_{h-1}. On a query it may answer
     yes: A_i <- A_i & Q_i for all i (if nonempty), or
     no on factor i: A_i <- A_i \ Q_i, other factors unchanged (if nonempty).
   mode 0: L(A,t) = min over queries (or pass) of max over these responses; L(A,0) = prod |A_i|.
   mode 2: as mode 0, but the learner may only ask queries that are unmixed for A: A_i is inside Q_i for every
           factor i but at most one. For such queries the true consistent set stays the rectangle A, so mode 2 equals
           the exact frontier R_unmixed of learners restricted to unmixed queries.
   mode 3: decision version for one budget: does the rectangular adversary force at least K states after T
           queries? (usage: rect file T 3 K). Same game as mode 0, with the counting prune prod|A_i| < K.
   mode 1: greedy adversary: it always takes the response of largest product (ties: "no" before "yes",
           deeper factor first); value = min over learner strategies. This is an upper bound on L.
   Input: line 1 "h n_0 ... n_{h-1} M", then M lines "s_0 ... s_{h-1}" of 0/1 strings (the factors Q_i).
   Optional section after the queries: a line "SUB" and n_0 lines of n_0 integers, SUB[i][a] = index of x_i - x_a in
   Omega_0. Translations of the outer cell act on Omega_0 and fix every inner factor and every inner query factor, and
   they permute the outer query factors, so the game value is translation-invariant. Each rectangle is then stored in a
   canonical form: the least of the translates A_0 - a, a in A_0 (lexicographic on words).
   Usage: rect file T mode    prints the value for t = 0..T and the number of memoised states. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifndef W
#define W 4
#endif
#ifndef HBITS
#define HBITS 23
#endif
typedef struct { uint64_t w[W]; } set_t;
static int H, nsz[16], off[16], nw[16], M, MODE;
static set_t *Q;
static inline int pcf(const set_t *s, int i){int c=0;for(int k=off[i];k<off[i]+nw[i];k++)c+=__builtin_popcountll(s->w[k]);return c;}
static inline long prod(const set_t *s){long p=1;for(int i=0;i<H;i++)p*=pcf(s,i);return p;}
typedef struct { set_t s; int16_t t; int32_t v; } ent;   /* v = 0 means empty slot */
static ent *T; static long stored=0;
static int *SUB=0;
static void canon(set_t *A){
  if(!SUB) return; int n0=nsz[0], pts[4096], np=0;
  for(int b=0;b<n0;b++) if(A->w[off[0]+(b>>6)]>>(b&63)&1) pts[np++]=b;
  set_t best; int have=0;
  for(int j=0;j<np;j++){ set_t c; memset(&c,0,sizeof c); int a=pts[j];
    for(int k=0;k<np;k++){ int i=SUB[pts[k]*n0+a]; c.w[off[0]+(i>>6)]|=1ULL<<(i&63); }
    int better=!have; if(have) for(int k=off[0]+nw[0]-1;k>=off[0];k--){ if(c.w[k]!=best.w[k]){ better=c.w[k]<best.w[k]; break; } }
    if(better){ best=c; have=1; } }
  for(int k=off[0];k<off[0]+nw[0];k++) A->w[k]=best.w[k];
}
static uint64_t hsh(const set_t *s,int t){uint64_t h=1469598103934665603ULL^(uint64_t)t*0x9E3779B97F4A7C15ULL;for(int i=0;i<W;i++){h^=s->w[i];h*=1099511628211ULL;h^=h>>31;}return h;}
static int look(const set_t *s,int t){uint64_t m=(1UL<<HBITS)-1,h=hsh(s,t)&m;for(int k=0;k<16;k++){ent*e=&T[(h+k)&m];if(!e->v)return -1;if(e->t==t&&!memcmp(&e->s,s,sizeof(set_t)))return e->v;}return -1;}
static void store(const set_t *s,int t,int v){uint64_t m=(1UL<<HBITS)-1,h=hsh(s,t)&m;for(int k=0;k<16;k++){ent*e=&T[(h+k)&m];if(!e->v||k==15){if(!e->v)stored++;e->s=*s;e->t=t;e->v=v;return;}}}
static long val(const set_t *A0,int t){
  if(t==0) return prod(A0);
  set_t Ac=*A0; canon(&Ac); const set_t *A=&Ac;
  int r=look(A,t); if(r>0) return r;
  long best=val(A,t-1);                      /* passing is allowed: R and L are non-increasing in t */
  if(best>1) for(int q=0;q<M;q++){
    set_t resp[17]; long pr[17]; int nr=0, useless=0;
    if(MODE==2){ int bad=0; for(int i=0;i<H;i++){ for(int k=off[i];k<off[i]+nw[i];k++) if(A->w[k]&~Q[q].w[k]){ bad++; break; } } if(bad>1) continue; }
    set_t y; int ye=1; for(int k=0;k<W;k++) y.w[k]=A->w[k]&Q[q].w[k];
    for(int i=0;i<H;i++) if(!pcf(&y,i)) ye=0;
    if(ye){ if(!memcmp(&y,A,sizeof y)) useless=1; resp[nr]=y; pr[nr]=prod(&y); nr++; }
    for(int i=H-1;i>=0 && !useless;i--){
      set_t d=*A; int ne=0;
      for(int k=off[i];k<off[i]+nw[i];k++){ d.w[k]=A->w[k]&~Q[q].w[k]; if(d.w[k]) ne=1; }
      if(!ne) continue;
      if(!memcmp(&d,A,sizeof d)){ useless=1; break; }
      resp[nr]=d; pr[nr]=prod(&d); nr++;
    }
    if(useless||!nr) continue;
    if(MODE==1){ /* greedy: largest product; ties prefer "no" (listed after yes) and deeper factors (listed first) */
      int b=0; for(int j=1;j<nr;j++) if(pr[j]>pr[b] || (pr[j]==pr[b] && b==0 && ye)) b=j;
      long v=val(&resp[b],t-1); if(v<best) best=v;
    } else {
      int ord[17]; for(int j=0;j<nr;j++) ord[j]=j;
      for(int a=1;a<nr;a++){int x=ord[a],b=a-1;while(b>=0&&pr[ord[b]]<pr[x]){ord[b+1]=ord[b];b--;}ord[b+1]=x;}
      long mx=0; for(int j=0;j<nr;j++){ if(pr[ord[j]]<=mx) break; long v=val(&resp[ord[j]],t-1); if(v>mx) mx=v; if(mx>=best) break; }
      if(mx<best) best=mx;
    }
    if(best==1) break;
  }
  store(A,t,(int)best); return best;
}
static long KK;
static int dec(const set_t *A0,int t){            /* 1: adversary can force >= KK */
  if(prod(A0)<KK) return 0; if(t==0) return 1;
  set_t Ac=*A0; canon(&Ac); const set_t *A=&Ac;
  int r=look(A,t); if(r>0) return r==2;
  int ok=dec(A,t-1);
  for(int q=0;q<M && ok;q++){
    set_t resp[17]; long pr[17]; int nr=0, useless=0;
    set_t y; int ye=1; for(int k=0;k<W;k++) y.w[k]=A->w[k]&Q[q].w[k];
    for(int i=0;i<H;i++) if(!pcf(&y,i)) ye=0;
    if(ye){ if(!memcmp(&y,A,sizeof y)) useless=1; resp[nr]=y; pr[nr]=prod(&y); nr++; }
    for(int i=H-1;i>=0 && !useless;i--){
      set_t d=*A; int ne=0;
      for(int k=off[i];k<off[i]+nw[i];k++){ d.w[k]=A->w[k]&~Q[q].w[k]; if(d.w[k]) ne=1; }
      if(!ne) continue;
      if(!memcmp(&d,A,sizeof d)){ useless=1; break; }
      resp[nr]=d; pr[nr]=prod(&d); nr++;
    }
    if(useless||!nr) continue;
    int ord[17]; for(int j=0;j<nr;j++) ord[j]=j;
    for(int a=1;a<nr;a++){int x=ord[a],b=a-1;while(b>=0&&pr[ord[b]]<pr[x]){ord[b+1]=ord[b];b--;}ord[b+1]=x;}
    int any=0; for(int j=0;j<nr && !any;j++){ if(pr[ord[j]]<KK) break; if(dec(&resp[ord[j]],t-1)) any=1; }
    if(!any) ok=0;
  }
  store(A,t,ok?2:1); return ok;
}
int main(int argc,char**argv){
  FILE*fp=fopen(argv[1],"r"); int Tmax=atoi(argv[2]); MODE=atoi(argv[3]);
  if(fscanf(fp,"%d",&H)!=1) return 1; int w=0;
  for(int i=0;i<H;i++){ if(fscanf(fp,"%d",&nsz[i])!=1) return 1; off[i]=w; nw[i]=(nsz[i]+63)/64; w+=nw[i]; }
  if(w>W){ fprintf(stderr,"need W>=%d\n",w); return 2; }
  if(fscanf(fp,"%d",&M)!=1) return 1; Q=calloc(M,sizeof(set_t)); char*buf=malloc(5000);
  for(int q=0;q<M;q++) for(int i=0;i<H;i++){ if(fscanf(fp,"%s",buf)!=1) return 1;
    for(int b=0;b<nsz[i];b++) if(buf[b]=='1') Q[q].w[off[i]+(b>>6)]|=1ULL<<(b&63); }
  if(fscanf(fp,"%s",buf)==1 && !strcmp(buf,"SUB")){ int n0=nsz[0]; SUB=malloc(sizeof(int)*n0*n0);
    for(int i=0;i<n0*n0;i++) if(fscanf(fp,"%d",&SUB[i])!=1) return 1; }
  T=calloc(1UL<<HBITS,sizeof(ent)); set_t A; memset(&A,0,sizeof A);
  for(int i=0;i<H;i++) for(int b=0;b<nsz[i];b++) A.w[off[i]+(b>>6)]|=1ULL<<(b&63);
  if(MODE==3){ KK=atol(argv[4]); int r=dec(&A,Tmax); printf("%s K=%ld t=%d\nmemo %ld\n", r?"FORCES":"NOT", KK, Tmax, stored); return 0; }
  for(int t=0;t<=Tmax;t++){ printf("%ld%s",val(&A,t),t<Tmax?",":""); fflush(stdout); }
  printf("\nmemo %ld\n",stored); return 0;
}
