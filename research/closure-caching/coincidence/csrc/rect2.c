/* rect2: certifying search for rectangular-adversary thresholds (CERTIFICATES.md).
   Decides "the rectangular adversary forces at least K states after t queries" and, if so, writes a certificate.
   Symmetry: G = T x Lambda0, with T the translations of Omega_0 (table SUB, x -> x - a) and Lambda0 a list of
   product maps fixing 0 in Omega_0 (computed and checked by symmetry.py from the actual subspace action).
   Reductions used, each recorded in the certificate:
     - canonical form of a rectangle: min over lambda in Lambda0 of the translation-canonical form of lambda(A);
     - query orbits under the stabiliser of A in G: only one query per orbit is refuted, the others are mapped to it;
     - useless queries (a legal response equals A) are skipped: see the lemma in CERTIFICATES.md section 3.
   Input: the rect format (h, sizes, M, queries, SUB) followed by "LAMBDA m" and m groups of h permutation lines.
   Usage: rect2 file t K certfile      */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifndef W
#define W 4
#endif
#ifndef HBITS
#define HBITS 24
#endif
typedef struct { uint64_t w[W]; } set_t;
static int H, nsz[8], off[8], nw[8], M, NL;
static set_t *Q; static int *SUB; static int **LAM;    /* LAM[l] = concatenated perms, factor f at offset foff[f] */
static int foff[8];
static long KK;
static inline int bit(const set_t*s,int f,int b){return (s->w[off[f]+(b>>6)]>>(b&63))&1;}
static inline void setb(set_t*s,int f,int b){s->w[off[f]+(b>>6)]|=1ULL<<(b&63);}
static inline int pcf(const set_t*s,int f){int c=0;for(int k=off[f];k<off[f]+nw[f];k++)c+=__builtin_popcountll(s->w[k]);return c;}
static inline long prod(const set_t*s){long p=1;for(int f=0;f<H;f++)p*=pcf(s,f);return p;}
static int cmpset(const set_t*a,const set_t*b){for(int k=W-1;k>=0;k--){if(a->w[k]!=b->w[k])return a->w[k]<b->w[k]?-1:1;}return 0;}
/* apply group element (lambda l, then translation x -> x - a on factor 0) */
static void apply(const set_t*A,int l,int a,set_t*out){
  memset(out,0,sizeof *out);
  for(int f=0;f<H;f++) for(int b=0;b<nsz[f];b++) if(bit(A,f,b)){
    int x = l>=0 ? LAM[l][foff[f]+b] : b;
    if(f==0 && a>=0) x = SUB[x*nsz[0]+a];
    setb(out,f,x); }
}
static void canon(const set_t*A,set_t*out,int*bl,int*ba){
  int have=0;
  for(int l=0;l<NL;l++){
    set_t B; apply(A,l,-1,&B);
    int pts[4096],np=0; for(int b=0;b<nsz[0];b++) if(bit(&B,0,b)) pts[np++]=b;
    for(int j=0;j<np;j++){ set_t C; apply(&B,-1,pts[j],&C);
      if(!have||cmpset(&C,out)<0){*out=C;*bl=l;*ba=pts[j];have=1;} }
  }
}
/* memo */
typedef struct { set_t s; int16_t t; int8_t v; int32_t id; } ent;
static ent *T; static long nstored=0;
static uint64_t hsh(const set_t*s,int t){uint64_t h=1469598103934665603ULL^(uint64_t)t*0x9E3779B97F4A7C15ULL;for(int i=0;i<W;i++){h^=s->w[i];h*=1099511628211ULL;h^=h>>31;}return h;}
static ent* slot(const set_t*s,int t,int create){uint64_t m=(1UL<<HBITS)-1,h=hsh(s,t)&m;for(int k=0;k<64;k++){ent*e=&T[(h+k)&m];if(!e->v){if(create){e->s=*s;e->t=t;nstored++;return e;}return 0;}if(e->t==t&&!memcmp(&e->s,s,sizeof *s))return e;}
  if(create){fprintf(stderr,"memo table full\n");exit(3);} return 0;}
/* certificate records for successful nodes */
typedef struct { int q, resp, child, cl, ca; } rec;           /* informative orbit representative refuted */
typedef struct { int q, rep, gl, ga; } sym;                    /* q = g(rep), g in Stab(A) */
typedef struct { set_t s; int t; int nrec, nsym; rec *r; sym *y; } node;
static node *NODES; static long nnodes=0, capnodes=0;
static long nodes_searched=0;
static int resp_of(const set_t*A,int q,int r,set_t*out){   /* r=0 yes, r=f+1 no on factor f; returns 1 if legal */
  if(r==0){ for(int k=0;k<W;k++) out->w[k]=A->w[k]&Q[q].w[k]; for(int f=0;f<H;f++) if(!pcf(out,f)) return 0; return 1; }
  int f=r-1; *out=*A; int ne=0; for(int k=off[f];k<off[f]+nw[f];k++){ out->w[k]=A->w[k]&~Q[q].w[k]; if(out->w[k]) ne=1; } return ne;
}
static int useless(const set_t*A,int q){ set_t o; for(int r=0;r<=H;r++) if(resp_of(A,q,r,&o) && !memcmp(&o,A,sizeof o)) return 1; return 0; }
static int qindex(const set_t*R){ for(int q=0;q<M;q++) if(!memcmp(&Q[q],R,sizeof *R)) return q; return -1; }
static int dec(const set_t*A,int t);   /* A canonical; returns node id >= 0 on success, -1 on failure */
static int solve(const set_t*A0,int t,int*cl,int*ca){ set_t C; canon(A0,&C,cl,ca); return dec(&C,t); }
static int dec(const set_t*A,int t){
  if(prod(A)<KK) return -1;
  ent*e=slot(A,t,0); if(e) return e->v==2?e->id:-1;
  nodes_searched++;
  int nid=-1;
  if(t==0){ goto success; }
  {
  /* stabiliser of A in G and query orbits */
  int rep[1024], gl[1024], ga[1024]; for(int q=0;q<M;q++){rep[q]=q;gl[q]=-1;ga[q]=-1;}
  int np=0, pts0[4096]; for(int b=0;b<nsz[0];b++) if(bit(A,0,b)) pts0[np++]=b;
  for(int l=0;l<NL;l++){ set_t B; apply(A,l,-1,&B);
    int ok=1; for(int f=1;f<H && ok;f++) for(int k=off[f];k<off[f]+nw[f];k++) if(B.w[k]!=A->w[k]) ok=0;
    if(!ok) continue;
    for(int j=0;j<np;j++){ int b=pts0[j]; int a=SUB[b*nsz[0]+pts0[0]];   /* candidate: b - a = min(A0) */
      set_t C; apply(&B,-1,a,&C); if(memcmp(&C,A,sizeof C)) continue;
      if(l==0 && a==SUB[pts0[0]*nsz[0]+pts0[0]]) { /* identity candidate, fall through harmlessly */ }
      for(int q=0;q<M;q++){ if(rep[q]!=q) continue; set_t R; apply(&Q[q],l,a,&R); int q2=qindex(&R);
        if(q2<0){fprintf(stderr,"group does not preserve queries\n");exit(4);}
        if(q2>q && rep[q2]==q2){ rep[q2]=q; gl[q2]=l; ga[q2]=a; } }
    }
  }
  rec rs[1024]; int nr=0; sym ys[1024]; int ny=0;
  for(int q=0;q<M;q++){
    if(useless(A,q)) continue;
    if(rep[q]!=q){ ys[ny].q=q; ys[ny].rep=rep[q]; ys[ny].gl=gl[q]; ys[ny].ga=ga[q]; ny++; continue; }
    int order[16], no=0; long pr[16]; set_t out[16];
    for(int r=0;r<=H;r++){ if(resp_of(A,q,r,&out[no])){ pr[no]=prod(&out[no]); order[no]=r; no++; } }
    /* largest product first */
    for(int i=1;i<no;i++){ int j=i; while(j>0 && pr[j]>pr[j-1]){ long tp=pr[j];pr[j]=pr[j-1];pr[j-1]=tp; int to=order[j];order[j]=order[j-1];order[j-1]=to; set_t ts=out[j];out[j]=out[j-1];out[j-1]=ts; j--; } }
    int got=0;
    for(int i=0;i<no && !got;i++){ if(pr[i]<KK) break; int cl,ca; int c=solve(&out[i],t-1,&cl,&ca);
      if(c>=0){ rs[nr].q=q; rs[nr].resp=order[i]; rs[nr].child=c; rs[nr].cl=cl; rs[nr].ca=ca; nr++; got=1; } }
    if(!got){ ent*f=slot(A,t,1); f->v=1; return -1; }
  }
  if(nnodes==capnodes){ capnodes=capnodes?2*capnodes:1024; NODES=realloc(NODES,capnodes*sizeof(node)); }
  nid=nnodes++; NODES[nid].s=*A; NODES[nid].t=t; NODES[nid].nrec=nr; NODES[nid].nsym=ny;
  NODES[nid].r=malloc(sizeof(rec)*(nr?nr:1)); memcpy(NODES[nid].r,rs,sizeof(rec)*nr);
  NODES[nid].y=malloc(sizeof(sym)*(ny?ny:1)); memcpy(NODES[nid].y,ys,sizeof(sym)*ny);
  { ent*f=slot(A,t,1); f->v=2; f->id=nid; }
  return nid;
  }
success:
  if(nnodes==capnodes){ capnodes=capnodes?2*capnodes:1024; NODES=realloc(NODES,capnodes*sizeof(node)); }
  nid=nnodes++; NODES[nid].s=*A; NODES[nid].t=t; NODES[nid].nrec=0; NODES[nid].nsym=0; NODES[nid].r=0; NODES[nid].y=0;
  { ent*f=slot(A,t,1); f->v=2; f->id=nid; }
  return nid;
}
static void putset(FILE*fp,const set_t*s){ for(int f=0;f<H;f++){ fputc(' ',fp); for(int b=0;b<nsz[f];b++) fputc('0'+bit(s,f,b),fp);} }
int main(int argc,char**argv){
  FILE*fp=fopen(argv[1],"r"); int t=atoi(argv[2]); KK=atol(argv[3]);
  if(fscanf(fp,"%d",&H)!=1) return 1; int w=0;
  for(int i=0;i<H;i++){ if(fscanf(fp,"%d",&nsz[i])!=1) return 1; off[i]=w; nw[i]=(nsz[i]+63)/64; w+=nw[i]; }
  if(w>W){ fprintf(stderr,"need W>=%d\n",w); return 2; }
  int tot=0; for(int i=0;i<H;i++){ foff[i]=tot; tot+=nsz[i]; }
  if(fscanf(fp,"%d",&M)!=1) return 1; Q=calloc(M,sizeof(set_t)); char*buf=malloc(5000);
  for(int q=0;q<M;q++) for(int i=0;i<H;i++){ if(fscanf(fp,"%s",buf)!=1) return 1; for(int b=0;b<nsz[i];b++) if(buf[b]=='1') setb(&Q[q],i,b); }
  if(fscanf(fp,"%s",buf)!=1||strcmp(buf,"SUB")) return 5; SUB=malloc(sizeof(int)*nsz[0]*nsz[0]);
  for(int i=0;i<nsz[0]*nsz[0];i++) if(fscanf(fp,"%d",&SUB[i])!=1) return 1;
  if(fscanf(fp,"%s %d",buf,&NL)!=2||strcmp(buf,"LAMBDA")) return 6; LAM=malloc(sizeof(int*)*NL);
  for(int l=0;l<NL;l++){ LAM[l]=malloc(sizeof(int)*tot); for(int i=0;i<tot;i++) if(fscanf(fp,"%d",&LAM[l][i])!=1) return 1; }
  T=calloc(1UL<<HBITS,sizeof(ent));
  set_t A; memset(&A,0,sizeof A); for(int f=0;f<H;f++) for(int b=0;b<nsz[f];b++) setb(&A,f,b);
  int cl,ca; int root=solve(&A,t,&cl,&ca);
  printf("%s K=%ld t=%d searched=%ld memo=%ld certificate_nodes=%ld\n", root>=0?"FORCES":"NOT", KK, t, nodes_searched, nstored, nnodes);
  if(root>=0 && argc>4){
    FILE*out=fopen(argv[4],"w"); long nrec=0,nsym=0;
    fprintf(out,"CERT K %ld T %d ROOT %d ROOTMAP %d %d NODES %ld\n",KK,t,root,cl,ca,nnodes);
    for(long i=0;i<nnodes;i++){ node*nd=&NODES[i]; fprintf(out,"N %ld %d",i,nd->t); putset(out,&nd->s); fprintf(out," %d %d\n",nd->nrec,nd->nsym);
      for(int j=0;j<nd->nrec;j++){ rec*r=&nd->r[j]; fprintf(out,"R %d %d %d %d %d\n",r->q,r->resp,r->child,r->cl,r->ca); nrec++; }
      for(int j=0;j<nd->nsym;j++){ sym*y=&nd->y[j]; fprintf(out,"S %d %d %d %d\n",y->q,y->rep,y->gl,y->ga); nsym++; } }
    fclose(out); printf("certificate: %ld nodes, %ld refutation records, %ld symmetry records\n",nnodes,nrec,nsym);
  }
  return root>=0?0:7;
}
