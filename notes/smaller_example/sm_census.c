/* sm_census.c = quick_dec15/r5_census.c + mode N (only graphs that are NOT internally 6-connected), smaller_example round.
   r5_census.c (round 5, cycle 74): ALL bad-only Kempe classes, of ANY size, at degree-5 vertices.
   For a triangulation G and a vertex v of degree 5 with link r_0..r_4: a colouring of G - v is BAD if it uses four colours on the
   link (it does not extend to v).  A bad colouring is LOCKED if no single Kempe switch gives a colouring with <= 3 colours on the
   link; with the link reading a b a c d this is: the bc-component of the b vertex contains the c vertex AND its bd-component
   contains the d vertex (the only switches that can remove a colour from the link are the bc / bd switches at the three vertices
   whose colour occurs once; ab at the b vertex, ac at c, ad at d, cd always keep four colours).
   The union U of all bad-only classes is the largest set of bad colourings closed under Kempe switches.  Computation:
     pass 0: enumerate all colourings of G - v with link a b a c d in each of the 5 rotations (= all bad colourings up to names,
             each once); keep those that are locked AND all of whose switch neighbours are locked ("survivors");
     fixpoint: repeatedly delete a survivor that has a switch neighbour which is not a survivor.  What remains is U.
   Nothing about 20 states or words is assumed.
   usage:  plantri -m5 -a N | r5_census P            (every graph, every degree-5 vertex; link order = rotation order of plantri)
           r5_census W witness.txt [w ...]           (file with "V n" and "E a b" lines; default: all degree-5 vertices;
                                                      link order found by walking the link cycle)
           r5_census I < plantri-ascii          (as P, but only the internally 6-connected graphs of the input)
           r5_census X witness.txt              (only the internal-6-connectivity test)
   compile: gcc -O2 -DW32 (n <= 32), -DW64 (n <= 64), default unsigned __int128 (n <= 128). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#ifdef W32
typedef uint32_t MK;
static inline int ctzm(MK m){ return __builtin_ctz(m); }
#define MAXN 32
#elif defined(W64)
typedef uint64_t MK;
static inline int ctzm(MK m){ return __builtin_ctzll(m); }
#define MAXN 64
#else
typedef unsigned __int128 MK;
static inline int ctzm(MK m){ uint64_t lo=(uint64_t)m; return lo?__builtin_ctzll(lo):64+__builtin_ctzll((uint64_t)(m>>64)); }
#define MAXN 128
#endif
#define BIT(i) (((MK)1)<<(i))
static int n; static MK adj[MAXN], adjv[MAXN]; static int nbr[MAXN][MAXN], deg[MAXN];
static int r[5], order[MAXN], m, V;
static long long nbad, nlocked, nsurv0;
static unsigned char *surv=0; static size_t nsv=0, capsv=0; static int KL;   /* survivors: KL = n bytes each (canonical colours, 9 at v) */
static inline MK comp(int s, MK pq){ MK c=BIT(s), f=c; while(f){ MK g=0; while(f){ int u=ctzm(f); f&=f-1; g|=adjv[u]; } f=g&pq&~c; c|=f; } return c; }
static int locked(const MK*M){
  int col[5]; for(int k=0;k<5;k++){ MK b=BIT(r[k]); col[k]=(M[0]&b)?0:(M[1]&b)?1:(M[2]&b)?2:3; }
  if(((1<<col[0])|(1<<col[1])|(1<<col[2])|(1<<col[3])|(1<<col[4]))!=15) return 0;
  for(int k=0;k<5;k++) if(col[k]==col[(k+2)%5]){ int b=col[(k+1)%5], c=col[(k+3)%5], d=col[(k+4)%5];
    if(!(comp(r[(k+1)%5],M[b]|M[c])&BIT(r[(k+3)%5]))) return 0;
    if(!(comp(r[(k+1)%5],M[b]|M[d])&BIT(r[(k+4)%5]))) return 0; return 1; }
  return 0; }
static void canon(const MK*M, unsigned char*key){ int map[4]={-1,-1,-1,-1}, nx=0;
  for(int u=0;u<n;u++){ if(u==V){ key[u]=9; continue; } MK b=BIT(u); int c=(M[0]&b)?0:(M[1]&b)?1:(M[2]&b)?2:3; if(map[c]<0) map[c]=nx++; key[u]=map[c]; } }
static int allnb_locked(const MK*M){ MK N[4];
  for(int p=0;p<4;p++) for(int q=p+1;q<4;q++){ MK pq=M[p]|M[q], rem=pq;
    while(rem){ MK C=comp(ctzm(rem),pq); rem&=~C; if(C==pq) break;
      N[0]=M[0]; N[1]=M[1]; N[2]=M[2]; N[3]=M[3]; N[p]=(M[p]&~C)|(M[q]&C); N[q]=(M[q]&~C)|(M[p]&C);
      if(!locked(N)) return 0; } }
  return 1; }
static void store(const MK*M){ if(nsv==capsv){ capsv=capsv?2*capsv:1024; surv=realloc(surv,capsv*KL); if(!surv){ fprintf(stderr,"memory\n"); exit(1);} } canon(M,surv+nsv*KL); nsv++; }
static MK M[4];
static void rec(int idx){
  if(idx==m){ nbad++; if(locked(M)){ nlocked++; if(allnb_locked(M)){ nsurv0++; store(M); } } return; }
  int u=order[idx]; MK a=adjv[u], b=BIT(u);
  for(int c=0;c<4;c++) if(!(a&M[c])){ M[c]|=b; rec(idx+1); M[c]^=b; } }
static int cmpk(const void*a,const void*b){ return memcmp(a,b,KL); }
static long find(const unsigned char*key){ long lo=0, hi=(long)nsv-1; while(lo<=hi){ long mid=(lo+hi)/2; int c=memcmp(surv+mid*KL,key,KL); if(!c) return mid; if(c<0) lo=mid+1; else hi=mid-1; } return -1; }
static void key2M(const unsigned char*key, MK*Mo){ Mo[0]=Mo[1]=Mo[2]=Mo[3]=0; for(int u=0;u<n;u++) if(u!=V) Mo[key[u]]|=BIT(u); }
/* returns the number of colourings in U; sizes of the classes are printed when verbose */
static long fixpoint(int verbose){
  if(!nsv) return 0;
  qsort(surv,nsv,KL,cmpk);
  unsigned char*alive=malloc(nsv); memset(alive,1,nsv); unsigned char key[MAXN]; int changed=1; MK A[4], N[4];
  while(changed){ changed=0;
    for(size_t i=0;i<nsv;i++){ if(!alive[i]) continue; key2M(surv+i*KL,A); int ok=1;
      for(int p=0;p<4&&ok;p++) for(int q=p+1;q<4&&ok;q++){ MK pq=A[p]|A[q], rem=pq;
        while(rem){ MK C=comp(ctzm(rem),pq); rem&=~C; if(C==pq) break;
          N[0]=A[0]; N[1]=A[1]; N[2]=A[2]; N[3]=A[3]; N[p]=(A[p]&~C)|(A[q]&C); N[q]=(A[q]&~C)|(A[p]&C);
          canon(N,key); long j=find(key); if(j<0||!alive[j]){ ok=0; break; } } }
      if(!ok){ alive[i]=0; changed=1; } } }
  long tot=0; for(size_t i=0;i<nsv;i++) tot+=alive[i];
  if(tot&&verbose){   /* class sizes by search over the survivors */
    long*st=malloc(nsv*sizeof(long)); unsigned char*seen=calloc(nsv,1); printf("    class sizes:");
    for(size_t i0=0;i0<nsv;i0++){ if(!alive[i0]||seen[i0]) continue; long sp=0, sz=0; st[sp++]=i0; seen[i0]=1;
      while(sp){ long i=st[--sp]; sz++; key2M(surv+i*KL,A);
        for(int p=0;p<4;p++) for(int q=p+1;q<4;q++){ MK pq=A[p]|A[q], rem=pq;
          while(rem){ MK C=comp(ctzm(rem),pq); rem&=~C; if(C==pq) break;
            N[0]=A[0]; N[1]=A[1]; N[2]=A[2]; N[3]=A[3]; N[p]=(A[p]&~C)|(A[q]&C); N[q]=(A[q]&~C)|(A[p]&C);
            canon(N,key); long j=find(key); if(j>=0&&!seen[j]){ seen[j]=1; st[sp++]=j; } } } }
      printf(" %ld",sz); }
    printf("\n"); free(st); free(seen); }
  free(alive); return tot; }
/* all bad-only classes at vertex v; link order in lk[5] */
static long at_vertex(int v,const int*lk,int verbose){
  V=v; for(int k=0;k<5;k++) r[k]=lk[k];
  for(int u=0;u<n;u++) adjv[u]=adj[u]&~BIT(v);
  /* static order: greedily the uncoloured vertex with most ordered neighbours */
  MK done=BIT(v); for(int k=0;k<5;k++) done|=BIT(r[k]); m=0;
  for(int it=0;it<n-6;it++){ int best=-1, bc=-1; for(int u=0;u<n;u++){ if(done&BIT(u)) continue; int c=0; MK x=adj[u]&done&~BIT(v); while(x){ c++; x&=x-1; } if(c>bc){ bc=c; best=u; } } order[m++]=best; done|=BIT(best); }
  nbad=nlocked=nsurv0=0; nsv=0; KL=n;
  static const int pat[5]={0,1,0,2,3};
  for(int k=0;k<5;k++){ M[0]=M[1]=M[2]=M[3]=0; for(int i=0;i<5;i++) M[pat[i]]|=BIT(r[(k+i)%5]); rec(0); }
  return fixpoint(verbose); }
/* internal 6-connectivity of a triangulation of minimum degree >= 5: no separating cycle of length 3 or 4, and every separating
   5-cycle leaves exactly two components one of which is a single vertex (in a plane triangulation a minimal cut induces a cycle). */
static MK compA(int s, MK allowed){ MK c=BIT(s), f=c; while(f){ MK g=0; while(f){ int u=ctzm(f); f&=f-1; g|=adj[u]; } f=g&allowed&~c; c|=f; } return c; }
static int popc(MK x){ int c=0; while(x){ c++; x&=x-1; } return c; }
static int cyc_bad; static MK ALLV;
static void cyc(int a,int last,MK used,int len,int first){
  if(cyc_bad) return;
  if(len>=3&&(adj[last]&BIT(a))&&first<last){ MK rest=ALLV&~used; MK c1=compA(ctzm(rest),rest);
    if(c1!=rest){ if(len<5){ cyc_bad=1; return; } int n1=popc(c1), n2=popc(rest)-n1; MK r2=rest&~c1; MK c2=compA(ctzm(r2),r2); if(c2!=r2||(n1>1&&n2>1)){ cyc_bad=1; return; } } }
  if(len==5) return;
  MK x=adj[last]&~used; while(x){ int u=ctzm(x); x&=x-1; if(u<a) continue; cyc(a,u,used|BIT(u),len+1,len==1?u:first); if(cyc_bad) return; } }
static int i6c(void){ ALLV=0; for(int u=0;u<n;u++){ ALLV|=BIT(u); if(deg[u]<5) return 0; } cyc_bad=0; for(int a=0;a<n&&!cyc_bad;a++) cyc(a,a,BIT(a),1,-1); return !cyc_bad; }
int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: r5_census P < plantri-ascii   |   r5_census W witness.txt [w ...]\n"); return 1; }
  if(argv[1][0]=='P'||argv[1][0]=='I'||argv[1][0]=='N'){ int only6=argv[1][0]=='I', not6=argv[1][0]=='N'; long long nall=0;
    static char line[1<<16]; long long ng=0, npairs=0, tb=0, tl=0, ts=0, tu=0, gl=0, maxl=0;
    while(fgets(line,sizeof line,stdin)){ char*p=line; n=strtol(p,&p,10); if(n<4||n>MAXN) continue; while(*p==' ') p++;
      for(int i=0;i<n;i++){ adj[i]=0; deg[i]=0; while(*p&&*p!=','&&*p!='\n'&&*p!='\r'){ int j=(unsigned char)*p-'a'; nbr[i][deg[i]++]=j; adj[i]|=BIT(j); p++; } if(*p==',') p++; }
      nall++; if(only6&&!i6c()) continue; if(not6&&i6c()) continue;
      ng++;
      for(int v=0;v<n;v++) if(deg[v]==5){ npairs++; long u=at_vertex(v,nbr[v],0); tb+=nbad; tl+=nlocked; ts+=nsurv0; tu+=u; if(nlocked) gl++; if(nlocked>maxl) maxl=nlocked;
        if(u){ printf("BAD-ONLY: graph %lld (n = %d), vertex %d: %ld colourings in bad-only classes; bad %lld locked %lld\n  %s",ng,n,v,u,nbad,nlocked,line); at_vertex(v,nbr[v],1); fflush(stdout); } } }
    if(only6) printf("input graphs %lld, internally 6-connected %lld; the following line counts only those\n",nall,ng);
    if(not6) printf("input graphs %lld, NOT internally 6-connected %lld; the following line counts only those\n",nall,ng);
    printf("graphs %lld, pairs (G, v) with deg v = 5: %lld, bad colourings %lld, locked %lld (pairs with a locked colouring: %lld, largest number at one pair %lld), locked with all switch neighbours locked %lld, colourings in bad-only classes %lld\n",ng,npairs,tb,tl,gl,maxl,ts,tu);
    return 0; }
  FILE*f=fopen(argv[2],"r"); if(!f){ fprintf(stderr,"no file\n"); return 1; } char line[1024]; n=0;
  while(fgets(line,sizeof line,f)){ int a,b; if(sscanf(line,"V %d",&a)==1){ n=a; if(n>MAXN){ fprintf(stderr,"n too large for this mask type\n"); return 1; } } else if(sscanf(line,"E %d %d",&a,&b)==2){ adj[a]|=BIT(b); adj[b]|=BIT(a); } }
  for(int u=0;u<n;u++){ deg[u]=0; MK x=adj[u]; while(x){ deg[u]++; x&=x-1; } }
  if(argv[1][0]=='X'){ printf("%s: n = %d, internally 6-connected: %s\n",argv[2],n,i6c()?"yes":"no"); return 0; }
  for(int v=0;v<n;v++){ if(deg[v]!=5) continue;
    if(argc>3){ int ok=0; for(int i=3;i<argc;i++) if(atoi(argv[i])==v) ok=1; if(!ok) continue; }
    int lk[5], cnt=0; MK nb=adj[v]; int s=ctzm(nb), prev=-1, cur=s; lk[cnt++]=s;
    while(cnt<5){ MK x=adj[cur]&nb; if(prev>=0) x&=~BIT(prev); if(!x){ cnt=-1; break; } int nx=ctzm(x); if(nx==s) break; lk[cnt++]=nx; prev=cur; cur=nx; }
    if(cnt!=5||!(adj[lk[4]]&BIT(lk[0]))){ printf("w = %d: link is not an induced 5-cycle walk, skipped\n",v); continue; }
    long u=at_vertex(v,lk,1);
    printf("w = %d: bad colourings %lld, locked %lld, locked with all switch neighbours locked %lld, colourings in bad-only classes %ld\n",v,nbad,nlocked,nsurv0,u);
    fflush(stdout); }
  return 0; }
