/* rs_kempe.c -- referee's independent Kempe-class code (written from scratch; shares no code with sm_census.c / r5_census.c).
   Colourings of G - v are stored up to colour names (canonical: colours renamed by first appearance in vertex-index order).
   Mode A (all classes):   rs_kempe A SEED PROB < plantri-ascii
        each input graph kept with probability PROB (deterministic LCG with SEED); for every degree-5 vertex v of a kept graph:
        enumerate ALL proper 4-colourings of G - v, join every colouring to every single-chain switch (union-find; every
        switch neighbour is looked up and must exist), and report totals: colourings, classes, bad (4 colours on N(v)),
        locked (bad, and EVERY switch neighbour has 4 colours on N(v), checked by performing the switch), surv0 (locked and
        every switch neighbour locked), and colourings lying in classes all of whose members are bad (= bad-only classes).
        Printed with the same field meanings as sm_census P so totals can be compared.
   Mode B (bad-only classes only, large graphs):   rs_kempe B file.txt [w]    ("V n" / "E a b" format; default w = 0)
        enumerate only bad colourings (link coloured in each of the 5 patterns up to names), keep the locked ones (direct
        check), join locked colourings along switches; a union-find component is a Kempe class iff no member has a switch
        neighbour outside the locked set; report the sizes of these (bad-only) classes.
   Mode W: as A but for one V/E file at its vertex w (small graphs).
   gcc -O2 -o rs_kempe rs_kempe.c */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define MAXN 100
static int N, nb[MAXN][MAXN], dg[MAXN];          /* full graph */
static int nv, a2[MAXN][MAXN], d2[MAXN];          /* G - v, relabelled 0..nv-1 */
static int lk[5];                                 /* link vertices (relabelled) */
typedef struct { uint64_t w[4]; } Key;            /* 2 bits per vertex, up to 128 vertices */
static Key *keys; static int *par; static size_t nk, capk;
static int64_t *ht; static size_t hcap;
static uint64_t hkey(const Key*k){ uint64_t h=1469598103934665603ULL; for(int i=0;i<4;i++){ h^=k->w[i]; h*=1099511628211ULL; h^=h>>29; } return h; }
static void encode(const unsigned char*c, Key*k){ int map[4]={-1,-1,-1,-1}, nx=0; memset(k,0,sizeof *k);
  for(int u=0;u<nv;u++){ int x=c[u]; if(map[x]<0) map[x]=nx++; k->w[u>>5]|=((uint64_t)map[x])<<(2*(u&31)); } }
static void decode(const Key*k, unsigned char*c){ for(int u=0;u<nv;u++) c[u]=(k->w[u>>5]>>(2*(u&31)))&3; }
static void rehash(void){ size_t nc=hcap?hcap*2:1<<16; free(ht); ht=malloc(nc*sizeof(int64_t)); for(size_t i=0;i<nc;i++) ht[i]=-1; hcap=nc;
  for(size_t i=0;i<nk;i++){ size_t h=hkey(&keys[i])&(hcap-1); while(ht[h]>=0) h=(h+1)&(hcap-1); ht[h]=i; } }
static int64_t find_key(const Key*k){ if(!hcap) return -1; size_t h=hkey(k)&(hcap-1); while(ht[h]>=0){ if(!memcmp(&keys[ht[h]],k,sizeof *k)) return ht[h]; h=(h+1)&(hcap-1); } return -1; }
static int insert_key(const Key*k){ /* returns 1 if new */
  if(find_key(k)>=0) return 0;
  if(nk==capk){ capk=capk?capk*2:1<<16; keys=realloc(keys,capk*sizeof(Key)); if(!keys){ fprintf(stderr,"mem\n"); exit(1);} }
  keys[nk++]=*k; if(2*nk>hcap) rehash(); else { size_t h=hkey(k)&(hcap-1); while(ht[h]>=0) h=(h+1)&(hcap-1); ht[h]=nk-1; } return 1; }
static void reset(void){ nk=0; if(hcap){ for(size_t i=0;i<hcap;i++) ht[i]=-1; } }
static int uf(int x){ while(par[x]!=x){ par[x]=par[par[x]]; x=par[x]; } return x; }
static int ncol_link(const unsigned char*c){ int m=0; for(int i=0;i<5;i++) m|=1<<c[lk[i]]; return __builtin_popcount(m); }
/* enumerate all switch neighbours of c: calls f(d) for each (d = switched colouring); whole-pair switches included */
static int stk[MAXN], comp[MAXN], mark[MAXN], stamp;
typedef void (*nbfn)(const unsigned char*);
static void each_switch(const unsigned char*c, nbfn f){ unsigned char d[MAXN];
  for(int p=0;p<4;p++) for(int q=p+1;q<4;q++){ stamp++;
    for(int s=0;s<nv;s++){ if((c[s]!=p&&c[s]!=q)||mark[s]==stamp) continue;
      int sp=0, nc=0; stk[sp++]=s; mark[s]=stamp;
      while(sp){ int x=stk[--sp]; comp[nc++]=x; for(int j=0;j<d2[x];j++){ int y=a2[x][j]; if(mark[y]!=stamp&&(c[y]==p||c[y]==q)){ mark[y]=stamp; stk[sp++]=y; } } }
      memcpy(d,c,nv); for(int i=0;i<nc;i++){ int x=comp[i]; d[x]=(c[x]==p)?q:p; } f(d); } } }
/* ---------- enumeration ---------- */
static int ord[MAXN], pos_[MAXN]; static unsigned char cc[MAXN]; static long long nenum;
static void (*leaf)(void);
static void rec(int i, int maxc){ if(i==nv){ nenum++; leaf(); return; } int u=ord[i];
  int lim=maxc+1; if(lim>4) lim=4;
  for(int c=0;c<lim;c++){ int ok=1; for(int j=0;j<d2[u];j++){ int y=a2[u][j]; if(pos_[y]<i&&cc[y]==c){ ok=0; break; } } if(ok){ cc[u]=c; rec(i+1, c==maxc?maxc+1:maxc); } } }
static void leaf_all(void){ Key k; encode(cc,&k); if(!insert_key(&k)){ fprintf(stderr,"duplicate colouring in enumeration\n"); exit(2);} }
/* ---------- build G - v ---------- */
static int setup(int v){ int id[MAXN]; nv=0; for(int u=0;u<N;u++) if(u!=v) id[u]=nv++; else id[u]=-1;
  for(int u=0;u<N;u++) if(u!=v){ int x=id[u]; d2[x]=0; for(int j=0;j<dg[u];j++) if(nb[u][j]!=v) a2[x][d2[x]++]=id[nb[u][j]]; }
  if(dg[v]!=5) return 0; for(int i=0;i<5;i++) lk[i]=id[nb[v][i]];
  /* BFS order from link vertex lk[0] */
  int seen[MAXN]={0}, h=0, t=0; ord[t++]=lk[0]; seen[lk[0]]=1;
  while(h<t){ int x=ord[h++]; for(int j=0;j<d2[x];j++){ int y=a2[x][j]; if(!seen[y]){ seen[y]=1; ord[t++]=y; } } }
  if(t!=nv){ fprintf(stderr,"G-v disconnected\n"); exit(3);} for(int i=0;i<nv;i++) pos_[ord[i]]=i; return 1; }
/* ---------- mode A ---------- */
static int locked_fast(const unsigned char*c);
static long long T_cols, T_cls, T_bad, T_lock, T_surv, T_bo, T_pairs, T_graphs, T_bopairs;
static int cur_i, cur_flag; static unsigned char *lockf;
static void nb_union(const unsigned char*d){ Key k; encode(d,&k); int64_t j=find_key(&k); if(j<0){ fprintf(stderr,"switch neighbour missing\n"); exit(4);} int a=uf(cur_i), b=uf((int)j); if(a!=b) par[a]=b; if(ncol_link(d)<4) cur_flag=0; }
static void nb_lockchk(const unsigned char*d){ Key k; encode(d,&k); int64_t j=find_key(&k); if(!lockf[j]) cur_flag=0; }
static void do_pair_all(int v){
  if(!setup(v)) return; reset(); nenum=0; leaf=leaf_all; rec(0,0);
  par=realloc(par,nk*sizeof(int)); for(size_t i=0;i<nk;i++) par[i]=i;
  lockf=realloc(lockf,nk); unsigned char c[MAXN];
  long long bad=0, lock=0, surv=0;
  for(size_t i=0;i<nk;i++){ decode(&keys[i],c); cur_i=i; cur_flag=1; each_switch(c,nb_union); int b=ncol_link(c)==4; bad+=b; lockf[i]=b&&cur_flag; lock+=lockf[i]; if(locked_fast(c)!=lockf[i]){ fprintf(stderr,"locked_fast disagrees\n"); exit(7);} }
  for(size_t i=0;i<nk;i++) if(lockf[i]){ decode(&keys[i],c); cur_flag=1; each_switch(c,nb_lockchk); surv+=cur_flag; }
  /* classes all bad */
  unsigned char*allbad=malloc(nk); long long*sz=calloc(nk,sizeof(long long)); memset(allbad,1,nk); long long ncls=0, bo=0;
  for(size_t i=0;i<nk;i++){ int r=uf(i); decode(&keys[i],c); if(ncol_link(c)<4) allbad[r]=0; sz[r]++; }
  for(size_t i=0;i<nk;i++) if(uf(i)==(int)i){ ncls++; if(allbad[i]){ bo+=sz[i]; } }
  if(bo){ T_bopairs++; printf("BAD-ONLY at vertex %d: %lld colourings\n",v,bo); }
  free(allbad); free(sz);
  T_pairs++; T_cols+=nk; T_cls+=ncls; T_bad+=bad; T_lock+=lock; T_surv+=surv; T_bo+=bo; }
/* ---------- mode B ---------- */
static long long B_bad;
static void nb_lockdirect(const unsigned char*d){ if(ncol_link(d)<4) cur_flag=0; }
/* direct lockedness test restricted to the switches that can change link colours: components containing a link vertex
   (a switch of a component avoiding N(v) leaves the link colours unchanged, so it can never reduce them) */
static int locked_fast(const unsigned char*c){
  if(ncol_link(c)<4) return 0;
  for(int p=0;p<4;p++) for(int q=p+1;q<4;q++){ int st0=stamp+1;
    for(int i=0;i<5;i++){ int s=lk[i]; if((c[s]!=p&&c[s]!=q)||mark[s]>=st0) continue;
      stamp++; int sp=0; stk[sp++]=s; mark[s]=stamp;
      while(sp){ int x=stk[--sp]; for(int j=0;j<d2[x];j++){ int y=a2[x][j]; if(mark[y]!=stamp&&(c[y]==p||c[y]==q)){ mark[y]=stamp; stk[sp++]=y; } } }
      int m=0; for(int k=0;k<5;k++){ int x=lk[k]; int cx=c[x]; if(mark[x]==stamp) cx=p+q-cx; m|=1<<cx; }
      if(__builtin_popcount(m)<4) return 0; } }
  return 1; }
static void leaf_bad2(void){ B_bad++; if(locked_fast(cc)){ Key k; encode(cc,&k); insert_key(&k); } }
static unsigned char*leaky;
static void nb_B(const unsigned char*d){ Key k; encode(d,&k); int64_t j=find_key(&k); if(j<0){ leaky[cur_i]=1; return; } int a=uf(cur_i), b=uf((int)j); if(a!=b) par[a]=b; }
static void do_pair_B(int v){
  if(!setup(v)){ printf("vertex %d not of degree 5\n",v); return; }
  /* order: link first, then greedily most coloured neighbours */
  int done[MAXN]={0}; int t=0; for(int i=0;i<5;i++){ ord[t++]=lk[i]; done[lk[i]]=1; }
  while(t<nv){ int best=-1, bc=-1; for(int u=0;u<nv;u++) if(!done[u]){ int c=0; for(int j=0;j<d2[u];j++) c+=done[a2[u][j]]; if(c>bc){ bc=c; best=u; } } ord[t++]=best; done[best]=1; }
  for(int i=0;i<nv;i++) pos_[ord[i]]=i;
  reset(); B_bad=0; static const int pat[5]={0,1,0,2,3};
  for(int r=0;r<5;r++){ for(int i=0;i<5;i++) cc[lk[(r+i)%5]]=pat[i];
    /* recurse over ord[5..] with all 4 colours (link already uses all four, so names are fixed) */
    leaf=leaf_bad2; nenum=0;
    /* simple recursion */
    int i=5; int stackc[MAXN]; stackc[i]=-1;
    while(i>=5){ int u=ord[i]; int c=stackc[i]+1; int placed=0;
      for(;c<4;c++){ int ok=1; for(int j=0;j<d2[u];j++){ int y=a2[u][j]; if(pos_[y]<i&&cc[y]==c){ ok=0; break; } } if(ok){ placed=1; break; } }
      if(!placed){ i--; continue; }
      stackc[i]=c; cc[u]=c;
      if(i==nv-1){ leaf(); continue; }
      i++; stackc[i]=-1; }
  }
  size_t nl=nk; par=realloc(par,nl*sizeof(int)); for(size_t i=0;i<nl;i++) par[i]=i; leaky=calloc(nl,1); unsigned char c[MAXN];
  for(size_t i=0;i<nl;i++){ decode(&keys[i],c); cur_i=i; each_switch(c,nb_B); }
  if(nk!=nl){ fprintf(stderr,"locked set grew?\n"); exit(5);}
  unsigned char*lr=calloc(nl,1); long long*sz=calloc(nl,sizeof(long long));
  for(size_t i=0;i<nl;i++){ int r=uf(i); if(leaky[i]) lr[r]=1; sz[r]++; }
  long long tot=0; printf("vertex %d: bad %lld, locked %zu, bad-only class sizes:",v,B_bad,nl);
  for(size_t i=0;i<nl;i++) if(uf(i)==(int)i&&!lr[i]){ printf(" %lld",sz[i]); tot+=sz[i]; }
  printf("  (total %lld)\n",tot); fflush(stdout); free(lr); free(sz); free(leaky); }
static int read_ve(const char*fn){ FILE*f=fopen(fn,"r"); if(!f) return 0; char line[512]; int a,b; static int A[MAXN][MAXN]; memset(A,0,sizeof A); N=0;
  while(fgets(line,sizeof line,f)){ if(sscanf(line,"V %d",&a)==1) N=a; else if(sscanf(line,"E %d %d",&a,&b)==2){ A[a][b]=A[b][a]=1; } }
  fclose(f);
  /* rotation not needed except the link order: order N(v) cyclically when used (done per vertex below) */
  for(int u=0;u<N;u++){ dg[u]=0; for(int w=0;w<N;w++) if(A[u][w]) nb[u][dg[u]++]=w; }
  /* reorder each degree-5 neighbourhood as a cycle */
  for(int u=0;u<N;u++) if(dg[u]==5){ int L[5], used[5]={0}; L[0]=nb[u][0]; used[0]=1;
    for(int k=1;k<5;k++){ int found=0; for(int j=0;j<5;j++) if(!used[j]&&A[L[k-1]][nb[u][j]]){ L[k]=nb[u][j]; used[j]=1; found=1; break; } if(!found){ L[0]=-1; break; } }
    if(L[0]>=0) for(int k=0;k<5;k++) nb[u][k]=L[k]; }
  return 1; }
int main(int argc,char**argv){
  if(argc<2) return 1;
  if(argv[1][0]=='A'){ unsigned long long s=strtoull(argv[2],0,10); double p=atof(argv[3]); static char line[1<<16];
    while(fgets(line,sizeof line,stdin)){ char*q=line; int n=strtol(q,&q,10); if(n<4||n>MAXN) { fprintf(stderr,"bad n\n"); exit(6);} while(*q==' ') q++;
      s=s*6364136223846793005ULL+1442695040888963407ULL; double x=(double)(s>>11)/9007199254740992.0; if(x>=p) continue;
      N=n; for(int i=0;i<n;i++){ dg[i]=0; while(*q&&*q!=','&&*q!='\n'){ nb[i][dg[i]++]=(unsigned char)*q-'a'; q++; } if(*q==',') q++; }
      T_graphs++; for(int v=0;v<n;v++) if(dg[v]==5) do_pair_all(v); }
    printf("graphs %lld, pairs (G, v) with deg v = 5: %lld, colourings %lld, classes %lld, bad colourings %lld, locked %lld, locked with all switch neighbours locked %lld, colourings in bad-only classes %lld (pairs with one: %lld)\n",T_graphs,T_pairs,T_cols,T_cls,T_bad,T_lock,T_surv,T_bo,T_bopairs);
    return 0; }
  if(!read_ve(argv[2])){ fprintf(stderr,"no file\n"); return 1; }
  int w=argc>3?atoi(argv[3]):0;
  if(argv[1][0]=='B'){ do_pair_B(w); return 0; }
  if(argv[1][0]=='W'){ T_graphs=1; do_pair_all(w); printf("pairs %lld colourings %lld classes %lld bad %lld locked %lld surv0 %lld bad-only colourings %lld\n",T_pairs,T_cols,T_cls,T_bad,T_lock,T_surv,T_bo); return 0; }
  return 1; }
