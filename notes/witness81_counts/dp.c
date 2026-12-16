// frontier DP: counts proper 4-colourings of graph with some vertices precoloured; others processed in given order.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned __int128 u128;
typedef struct{uint64_t k;u128 v;}ent;
static ent*T;static uint64_t cap,cnt;
static uint64_t hs(uint64_t x){x^=x>>33;x*=0xff51afd7ed558ccdULL;x^=x>>33;x*=0xc4ceb9fe1a85ec53ULL;x^=x>>33;return x;}
// key stored as k+1 (0 = empty)
static ent*mk(uint64_t c){ent*t=calloc(c,sizeof(ent));if(!t){fprintf(stderr,"oom\n");exit(1);}return t;}
static void add(ent*t,uint64_t c,uint64_t key,u128 v,uint64_t*n){uint64_t h=hs(key)&(c-1);while(t[h].k&&t[h].k!=key+1)h=(h+1)&(c-1);if(!t[h].k){t[h].k=key+1;t[h].v=0;(*n)++;}t[h].v+=v;}
static void pr(u128 x){char b[50];int i=49;b[i]=0;if(!x)b[--i]='0';while(x){b[--i]='0'+(int)(x%10);x/=10;}puts(b+i);}
int main(int argc,char**argv){
  int n,m;scanf("%d %d",&n,&m);
  static int adj[200][200];static int deg[200];int a,b;
  for(int i=0;i<m;i++){scanf("%d %d",&a,&b);adj[a][deg[a]++]=b;adj[b][deg[b]++]=a;}
  int L;scanf("%d",&L);static int pre[200];for(int i=0;i<n;i++)pre[i]=-1;
  for(int i=0;i<L;i++){scanf("%d %d",&a,&b);pre[a]=b;}
  int K;scanf("%d",&K);int ord[200];static int pos[200];for(int i=0;i<n;i++)pos[i]=-1;
  for(int i=0;i<K;i++){scanf("%d",&ord[i]);pos[ord[i]]=i;}
  // last use
  int last[200];for(int i=0;i<K;i++){int v=ord[i];last[i]=i;for(int j=0;j<deg[v];j++){int u=adj[v][j];if(pos[u]>last[i])last[i]=pos[u];}}
  int slot[200],freeS[64],nf=0,maxs=0;for(int i=0;i<64;i++)freeS[nf++]=63-i;
  int fr[200][8],nfr[200];int sl[200];// frees after step i
  int freeing[200][64],nfree[200];
  // assign slots
  int cur=0;
  for(int i=0;i<K;i++){sl[i]=freeS[--nf];slot[i]=sl[i];cur++;if(cur>maxs)maxs=cur;
    nfree[i]=0;
    for(int j=0;j<=i;j++) if(last[j]==i){freeing[i][nfree[i]++]=j;}
    for(int j=0;j<nfree[i];j++){freeS[nf++]=slot[freeing[i][j]];cur--;}
  }
  if(maxs>31){fprintf(stderr,"width %d too big\n",maxs);return 1;}
  fprintf(stderr,"frontier max %d\n",maxs);
  cap=1<<10;T=mk(cap);cnt=0;add(T,cap,0,1,&cnt);
  for(int i=0;i<K;i++){
    int v=ord[i];int mask=15;
    for(int j=0;j<deg[v];j++){int u=adj[v][j];if(pre[u]>=0)mask&=~(1<<pre[u]);}
    int ns[16],nn=0;for(int j=0;j<deg[v];j++){int u=adj[v][j];if(pos[u]>=0&&pos[u]<i)ns[nn++]=slot[pos[u]];}
    uint64_t clr=0;for(int j=0;j<nfree[i];j++)clr|=3ULL<<(2*slot[freeing[i][j]]);
    uint64_t nc=cap;while(nc<cnt*8+1024)nc<<=1; // new table sized generously
    ent*N=mk(nc);uint64_t nn2=0;
    // growth: if out of space we re-run? use dynamic: size by cnt*4 (each state spawns <=3 children, merge reduces)
    for(uint64_t h=0;h<cap;h++)if(T[h].k){uint64_t s=T[h].k-1;
      int forb=0;for(int j=0;j<nn;j++)forb|=1<<((s>>(2*ns[j]))&3);
      for(int c=0;c<4;c++)if((mask>>c&1)&&!(forb>>c&1)){
        uint64_t t=s|((uint64_t)c<<(2*sl[i]));t&=~clr;
        if(nn2*2>nc){fprintf(stderr,"table overflow\n");return 2;}
        add(N,nc,t,T[h].v,&nn2);}}
    free(T);T=N;cap=nc;cnt=nn2;
  }
  u128 tot=0;for(uint64_t h=0;h<cap;h++)if(T[h].k)tot+=T[h].v;
  pr(tot);fprintf(stderr,"final states %llu\n",(unsigned long long)cnt);return 0;}
