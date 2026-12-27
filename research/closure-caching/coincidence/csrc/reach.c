/* Exact game check: can an adaptive strategy guarantee at most K consistent states after t membership queries?
   Input file: line 1 "N M", then M lines each a 0/1 string of length N (the yes-set of one query).
   Usage: reach file K t.  Prints YES (with the first query of a winning strategy) or NO, and node counts.
   Exhaustive depth-first search with memoisation; no heuristic pruning beyond the counting bound |S| <= K*2^t. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifndef W
#define W 8
#endif
typedef struct { uint64_t w[W]; } set_t;
static int N, M, K; static set_t *Q;
static inline int pc(const set_t *s){int c=0;for(int i=0;i<W;i++)c+=__builtin_popcountll(s->w[i]);return c;}
#define HBITS 22
typedef struct { set_t s; int8_t t; int8_t v; } ent;
static ent *H; static long nodes=0, hits=0;
static uint64_t hsh(const set_t *s,int t){uint64_t h=1469598103934665603ULL^t;for(int i=0;i<W;i++){h^=s->w[i];h*=1099511628211ULL;h^=h>>29;}return h;}
static int look(const set_t *s,int t){uint64_t h=hsh(s,t)&((1UL<<HBITS)-1);for(int k=0;k<8;k++){ent*e=&H[(h+k)&((1UL<<HBITS)-1)];if(e->t==0&&e->v==0)return -1;if(e->t==t&&!memcmp(&e->s,s,sizeof(set_t))){hits++;return e->v;}}return -1;}
static void store(const set_t *s,int t,int v){uint64_t h=hsh(s,t)&((1UL<<HBITS)-1);for(int k=0;k<8;k++){ent*e=&H[(h+k)&((1UL<<HBITS)-1)];if((e->t==0&&e->v==0)||k==7){e->s=*s;e->t=t;e->v=v?1:2;return;}}}
static int f(const set_t *S,int t,int *first){
  int n=pc(S); if(n<=K) return 1; if(t==0) return 0; if((long)n > ((long)K<<t)) return 0;
  int r=look(S,t); if(r>=0) return r==1;
  nodes++;
  int ord[1024], key[1024], cnt=0; set_t A[1024], B[1024];
  for(int j=0;j<M;j++){ set_t a,b; for(int i=0;i<W;i++){a.w[i]=S->w[i]&Q[j].w[i]; b.w[i]=S->w[i]&~Q[j].w[i];}
    int na=pc(&a), nb=pc(&b); if(!na||!nb) continue; int mx=na>nb?na:nb; if((long)mx > ((long)K<<(t-1))) continue;
    int dup=0; for(int c=0;c<cnt;c++){ if(!memcmp(&A[c],&a,sizeof a)||!memcmp(&A[c],&b,sizeof b)){dup=1;break;} } if(dup) continue;
    A[cnt]=a; B[cnt]=b; key[cnt]=mx; ord[cnt]=cnt; cnt++; }
  for(int i=1;i<cnt;i++){int x=ord[i],j=i-1;while(j>=0&&key[ord[j]]>key[x]){ord[j+1]=ord[j];j--;}ord[j+1]=x;}
  for(int c=0;c<cnt;c++){ int o=ord[c]; set_t *big=&A[o], *sm=&B[o]; if(pc(sm)>pc(big)){set_t*tmp=big;big=sm;sm=tmp;}
    if(f(big,t-1,0) && f(sm,t-1,0)){ store(S,t,1); if(first)*first=o; return 1; } }
  store(S,t,0); return 0;
}
int main(int argc,char**argv){
  FILE*fp=fopen(argv[1],"r"); K=atoi(argv[2]); int t=atoi(argv[3]);
  if(fscanf(fp,"%d %d",&N,&M)!=2) return 1; Q=calloc(M,sizeof(set_t)); char *buf=malloc(N+8);
  for(int j=0;j<M;j++){ if(fscanf(fp,"%s",buf)!=1) return 1; for(int i=0;i<N;i++) if(buf[i]=='1') Q[j].w[i>>6]|=1ULL<<(i&63); }
  H=calloc(1UL<<HBITS,sizeof(ent)); set_t S; memset(&S,0,sizeof S); for(int i=0;i<N;i++) S.w[i>>6]|=1ULL<<(i&63);
  int first=-1; int ok=f(&S,t,&first);
  printf("%s K=%d t=%d nodes=%ld hits=%ld\n", ok?"YES":"NO", K, t, nodes, hits); return 0;
}
