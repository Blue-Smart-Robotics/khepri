// kroute : routeur de labyrinthe multicouche sur grille, conflits negocies (PathFinder), pour finir les cartes KHEPRI.
// Entree texte (prep.py), sortie texte : T couche x1 y1 x2 y2 largeur net / V x y d h net / F net (echec)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <array>
#include <map>
#include <string>
#include <algorithm>
#include <queue>
#include <cstring>
#include <chrono>
using namespace std;
typedef float f32; typedef int32_t i32; typedef uint8_t u8; typedef uint16_t u16; typedef uint32_t u32;
struct Pt{f32 x,y;};
struct Shape{int kind; u32 mask; i32 net; f32 r,clr; vector<Pt> p; int flags;}; // kind 0 capsule, 1 polygone ; flags bit0 = CMS (pas de via dedans)
struct Hole{f32 x,y,r; i32 net;};
struct Cls{f32 h,c;};
struct Island{vector<int> sh; u32 plane=0;};
struct Net{vector<int> necks;f32 neckR=0;vector<u8> nearm;i32 kmin=0;vector<char> dead;i32 id; vector<int> cls; vector<Island> isl; f32 prio; string name; f32 vR,vH;};
f32 P=0.05,X0,Y0,edgeClr=0.3,holeClr=0.25,h2h=0.25,viaR=0.225,viaH=0.1,viaClr=0.125,viaCost=1.5; int NX,NY,NL,maxIter=60; size_t LS;
vector<Cls> C; vector<Shape> S,KO; vector<Hole> H; vector<Pt> E; vector<vector<Pt>> Eh; vector<Net> N; vector<f32> layCost; vector<vector<Pt>> planeOut; vector<int> planeLay;
inline f32 cx(int i){return X0+i*P;} inline f32 cy(int j){return Y0+j*P;}
inline size_t ID(int l,int i,int j){return (size_t)l*LS+(size_t)j*NX+i;}
inline f32 dseg(f32 px,f32 py,Pt a,Pt b){f32 vx=b.x-a.x,vy=b.y-a.y,n=vx*vx+vy*vy,t=n<=0?0:((px-a.x)*vx+(py-a.y)*vy)/n;t=t<0?0:t>1?1:t;f32 dx=px-a.x-t*vx,dy=py-a.y-t*vy;return sqrtf(dx*dx+dy*dy);}
bool inpoly(const vector<Pt>&p,f32 x,f32 y){bool c=false;for(size_t i=0,j=p.size()-1;i<p.size();j=i++)if((p[i].y>y)!=(p[j].y>y)&&x<(p[j].x-p[i].x)*(y-p[i].y)/(p[j].y-p[i].y)+p[i].x)c=!c;return c;}
f32 dist(const Shape&s,f32 x,f32 y){if(s.kind==0)return max(0.f,dseg(x,y,s.p[0],s.p[1])-s.r);if(inpoly(s.p,x,y))return 0;f32 d=1e9;for(size_t i=0,j=s.p.size()-1;i<s.p.size();j=i++)d=min(d,dseg(x,y,s.p[j],s.p[i]));return d;}
template<class F> void raster(const Shape&s,f32 R,F f){ // toutes les cellules a distance < R de la forme
  f32 a=1e9,b=1e9,c=-1e9,d=-1e9;for(auto&q:s.p){a=min(a,q.x);b=min(b,q.y);c=max(c,q.x);d=max(d,q.y);} f32 Q=R+(s.kind==0?s.r:0);
  int j0=max(0,(int)ceilf((b-Q-Y0)/P)),j1=min(NY-1,(int)floorf((d+Q-Y0)/P));
  if(s.kind==0){Pt A=s.p[0],B=s.p[1];f32 L=hypotf(B.x-A.x,B.y-A.y);f32 ux=L>0?(B.x-A.x)/L:1,uy=L>0?(B.y-A.y)/L:0;
    for(int j=j0;j<=j1;j++){f32 y=cy(j),lo=1e9,hi=-1e9;
      for(Pt q:{A,B}){f32 dy=y-q.y,h2=Q*Q-dy*dy;if(h2>=0){f32 w=sqrtf(h2);lo=min(lo,q.x-w);hi=max(hi,q.x+w);}}
      if(L>0){f32 dy=y-A.y; f32 l1=-1e9,h1=1e9; // |(x-Ax)*(-uy)+dy*ux|<=Q ; 0<=(x-Ax)*ux+dy*uy<=L
        if(fabsf(uy)>1e-6){f32 p=(dy*ux-Q)/uy,q=(dy*ux+Q)/uy;if(p>q)swap(p,q);l1=max(l1,p);h1=min(h1,q);}else if(fabsf(dy*ux)>Q){l1=1;h1=0;}
        if(fabsf(ux)>1e-6){f32 p=(0-dy*uy)/ux,q=(L-dy*uy)/ux;if(p>q)swap(p,q);l1=max(l1,p);h1=min(h1,q);}else if(dy*uy<0||dy*uy>L){l1=1;h1=0;}
        if(l1<=h1){lo=min(lo,A.x+l1);hi=max(hi,A.x+h1);}}
      if(lo>hi)continue; int i0=max(0,(int)ceilf((lo-X0)/P-1e-3)),i1=min(NX-1,(int)floorf((hi-X0)/P+1e-3));for(int i=i0;i<=i1;i++)f(i,j);}
  } else {int i0=max(0,(int)ceilf((a-Q-X0)/P)),i1=min(NX-1,(int)floorf((c+Q-X0)/P));
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++)if(dist(s,cx(i),cy(j))<Q+1e-4)f(i,j);}
}
vector<vector<i32>> hard; vector<i32> hardvia; vector<u8> noVia; vector<vector<u16>> occ; vector<u16> occvia,histv; vector<u16> hist; vector<u32> scratch; u32 scr=0;
inline void mk(i32&v,i32 net){if(v==0)v=net>0?net:-1;else if(v!=net)v=-1;}
struct Seg{int l;Pt a,b;f32 h;f32 c;}; struct Via{Pt c;};
map<int,vector<u8>> PM; vector<Shape> PLN;
struct Route{vector<Seg> s;vector<Via> v;vector<vector<u32>> st;vector<u32> stv;bool ok=false;bool failed=false;};
vector<Route> R;
void rip(int n){Route&r=R[n];for(size_t k=0;k<r.st.size();k++)for(u32 q:r.st[k])occ[k][q]--;for(u32 q:r.stv)occvia[q]--;r=Route();}
void stamp(int n){Route&r=R[n];f32 nvR=N[n].vR,nvH=N[n].vH;r.st.assign(C.size(),{});
  for(size_t k=0;k<C.size();k++){scr++;auto&L=r.st[k];
    for(auto&s:r.s){Shape q{0,0,0,s.h,0,{s.a,s.b},0};raster(q,C[k].h+max(C[k].c,s.c),[&](int i,int j){size_t id=ID(s.l,i,j);if(scratch[id]!=scr){scratch[id]=scr;L.push_back(id);}});}
    for(auto&v:r.v){Shape q{0,0,0,nvR,0,{v.c,v.c},0};for(int l=0;l<NL;l++)raster(q,C[k].h+max(C[k].c,viaClr),[&](int i,int j){size_t id=ID(l,i,j);if(scratch[id]!=scr){scratch[id]=scr;L.push_back(id);}});}
    for(u32 q:L)occ[k][q]++;}
  scr++;for(auto&s:r.s){Shape q{0,0,0,s.h,0,{s.a,s.b},0};raster(q,viaR+max(viaClr,s.c),[&](int i,int j){size_t id=ID(0,i,j);if(scratch[id]!=scr){scratch[id]=scr;r.stv.push_back(id);}});}
  for(auto&v:r.v){Shape q{0,0,0,nvR,0,{v.c,v.c},0};raster(q,max(viaR+viaClr,viaH+h2h+nvH-nvR),[&](int i,int j){size_t id=ID(0,i,j);if(scratch[id]!=scr){scratch[id]=scr;r.stv.push_back(id);}});}
  for(u32 q:r.stv)occvia[q]++;}
vector<i32> G; vector<u32> seen,done_,tg; vector<u8> par; u32 st=0;
static const int DX[8]={1,1,0,-1,-1,-1,0,1},DY[8]={0,1,1,1,0,-1,-1,-1};
struct Node{int l,i,j;};
inline int clsAt(int n,int k,size_t q){i32 h=hard[k][q],id=N[n].id;if(h==0||h==id)return k;auto&T=N[n];if(T.necks.empty()||!T.nearm[q%LS])return -1;for(int e:T.necks){if(C[e].h>=C[k].h)continue;h=hard[e][q];if(h==0||h==id)return e;}return -1;}
bool segfree(int l,int n,int k,int i0,int j0,int i1,int j1,bool soft){ // segment octilineaire
  int dx=(i1>i0)-(i1<i0),dy=(j1>j0)-(j1<j0),m=max(abs(i1-i0),abs(j1-j0));for(int t=0;t<=m;t++){size_t q=ID(l,i0+dx*t,j0+dy*t);int kc=clsAt(n,k,q);if(kc<0)return false;if(soft&&occ[kc][q])return false;}return true;}
// chemin d'une composante (cellules src) vers les ilots marques dans tg ; renvoie l'ilot atteint ou -1 ; -2-l : plan de la couche l
int astar(int n,int k,const vector<u32>&src,u32 planes,const vector<array<f32,4>>&boxes,f32 pres,vector<Node>&path,long limit=60000000){
  st++;typedef pair<i32,u32> Q;priority_queue<Q,vector<Q>,greater<Q>> q; i32 id=N[n].id; const f32 U=10; bool toPlane=planes!=0;
  auto heur=[&](int i,int j)->i32{ if(toPlane)return 0; f32 x=i,y=j,b=1e9;for(auto&B:boxes){f32 dx=max(max(B[0]-x,x-B[2]),0.f),dy=max(max(B[1]-y,y-B[3]),0.f);f32 d=max(dx,dy)+0.414f*min(dx,dy);b=min(b,d);}return (i32)(b*U*0.98f);};
  i32 vc=(i32)(viaCost/P*U); const vector<u8>*pmp=nullptr; if(planes){auto z=PM.find(id);if(z!=PM.end())pmp=&z->second;}
  for(u32 s:src){if(seen[s]==st)continue;int l=s/LS;size_t r=s%LS;int j=r/NX,i=r%NX;if(clsAt(n,k,s)<0)continue;seen[s]=st;G[s]=0;par[s]=255;q.push({heur(i,j),s});}
  u32 goal=0;int res=-1;long cnt=0;
  while(!q.empty()){auto [f,s]=q.top();q.pop();if(done_[s]==st)continue;done_[s]=st;if(++cnt>limit)break;int l=s/LS;size_t r=s%LS;int j=r/NX,i=r%NX;i32 g=G[s];
    if(tg[s]){goal=s;res=tg[s]-1;break;}
    if(par[s]>=32&&par[s]<255){goal=s;res=-2-l;break;}
    if(layCost[l]>0){for(int d=0;d<8;d++){int a=i+DX[d],b=j+DY[d];if(a<0||b<0||a>=NX||b>=NY)continue;size_t t=ID(l,a,b);if(done_[t]==st)continue;int kc=clsAt(n,k,t);if(kc<0)continue;
      f32 c=((d&1)?14.14f:10.f)*layCost[l]*(1+hist[t]*0.5f)+pres*occ[kc][t]*((d&1)?14.f:10.f)+(kc!=k?(kc==(N[n].necks.empty()?-1:N[n].necks[0])?5.f:12.f):0.f);i32 ng=g+(i32)c;if(seen[t]!=st||ng<G[t]){seen[t]=st;G[t]=ng;par[t]=d;q.push({ng+heur(a,b),(u32)t});}}}
    size_t v0=ID(0,i,j);i32 hv=hardvia[v0];
    if((hv==0||hv==id)&&!noVia[v0]){i32 ng=g+(i32)(vc*(1+histv[v0]*0.5f)+pres*occvia[v0]*200);
      for(int m=0;m<NL;m++){if(m==l)continue;size_t t=ID(m,i,j);bool pl=pmp&&(((*pmp)[v0]>>m)&1);if(!pl&&layCost[m]<=0)continue;if(done_[t]==st)continue;if(clsAt(n,k,t)<0)continue;
        if(pl){if(seen[t]!=st||ng<G[t]){seen[t]=st;G[t]=ng;par[t]=32+l;q.push({ng,(u32)t});}}
        else if(seen[t]!=st||ng<G[t]){seen[t]=st;G[t]=ng;par[t]=16+l;q.push({ng+heur(i,j),(u32)t});}}
    }
  }
  if(res==-1)return -1; path.clear();u32 s=goal;
  while(true){int l=s/LS;size_t r=s%LS;int j=r/NX,i=r%NX;path.push_back({l,i,j});u8 p=par[s];if(p==255)break;if(p>=32){s=ID(p-32,i,j);continue;}if(p>=16){s=ID(p-16,i,j);continue;}s=ID(l,i-DX[p],j-DY[p]);}
  reverse(path.begin(),path.end());return res;}
void smooth(int n,int k,vector<Node>&p,bool soft){ // raccourcis octilineaires, couche par couche
  vector<Node> o;size_t a=0;while(a<p.size()){size_t b=a;while(b+1<p.size()&&p[b+1].l==p[a].l)b++;
    vector<Node> q(p.begin()+a,p.begin()+b+1),w;w.push_back(q[0]);size_t i=0;
    while(i+1<q.size()){size_t best=i+1;Node m=q[i+1];bool two=false; size_t step=max((size_t)1,(q.size()-i)/400);
      for(size_t jx=q.size()-1;jx>i+1;jx=(jx>i+1+step?jx-step:i+1)){int dx=q[jx].i-q[i].i,dy=q[jx].j-q[i].j,s=min(abs(dx),abs(dy));int sx=(dx>0)-(dx<0),sy=(dy>0)-(dy<0);
        Node m1{q[i].l,q[i].i+sx*s,q[i].j+sy*s},m2{q[i].l,q[jx].i-sx*s,q[jx].j-sy*s};
        if(segfree(q[i].l,n,k,q[i].i,q[i].j,m1.i,m1.j,soft)&&segfree(q[i].l,n,k,m1.i,m1.j,q[jx].i,q[jx].j,soft)){best=jx;m=m1;two=true;break;}
        if(segfree(q[i].l,n,k,q[i].i,q[i].j,m2.i,m2.j,soft)&&segfree(q[i].l,n,k,m2.i,m2.j,q[jx].i,q[jx].j,soft)){best=jx;m=m2;two=true;break;}}
      if(two&&!(m.i==q[i].i&&m.j==q[i].j)&&!(m.i==q[best].i&&m.j==q[best].j))w.push_back(m);w.push_back(q[best]);i=best;}
    // fusion des points alignes
    vector<Node> z;for(auto&x:w){while(z.size()>=2){Node&u=z[z.size()-2],&v=z.back();long c=(long)(v.i-u.i)*(x.j-v.j)-(long)(v.j-u.j)*(x.i-v.i);long d=(long)(v.i-u.i)*(x.i-v.i)+(long)(v.j-u.j)*(x.j-v.j);if(c==0&&d>=0)z.pop_back();else break;}if(z.empty()||z.back().i!=x.i||z.back().j!=x.j)z.push_back(x);}
    for(auto&x:z)o.push_back(x);a=b+1;}
  p=o;}
bool routeNet(int n,f32 pres,bool softsmooth){Net&T=N[n];
  if(!T.necks.empty()&&T.nearm.empty()){T.nearm.assign(LS,0);for(auto&I:T.isl)for(int x:I.sh)raster(S[x],T.neckR,[&](int i,int j){T.nearm[ID(0,i,j)]=1;});}Route&r=R[n];r=Route();size_t m=T.isl.size();vector<char> in(m,0);
  // depart : ilot le plus gros (plan s'il y en a un)
  size_t s0=0;f32 bs=-1;for(size_t a=0;a<m;a++){f32 z=T.isl[a].plane?1e9:(f32)T.isl[a].sh.size();if(z>bs){bs=z;s0=a;}}
  u32 planes=T.isl[s0].plane;in[s0]=1;size_t left=m-1;bool all=true;vector<vector<u32>> cells(m);
  auto cellsOf=[&](size_t a){if(!cells[a].empty())return;scr++;for(int x:T.isl[a].sh){auto&s=S[x];for(int l=0;l<NL;l++)if((s.mask>>l)&1){size_t before=cells[a].size();raster(s,0.0f,[&](int i,int j){size_t id=ID(l,i,j);if(scratch[id]!=scr){scratch[id]=scr;cells[a].push_back(id);}});
        if(cells[a].size()==before){f32 x0=0,y0=0;for(auto&p:s.p){x0+=p.x;y0+=p.y;}x0/=s.p.size();y0/=s.p.size();int i=lroundf((x0-X0)/P),j=lroundf((y0-Y0)/P);if(i>=0&&j>=0&&i<NX&&j<NY)cells[a].push_back(ID(l,i,j));}}}};
  vector<u32> comp; // cellules de la composante principale (hors plan)
  if(!planes){cellsOf(s0);comp=cells[s0];} else {cellsOf(s0);comp=cells[s0];}
  while(left){ // avec plan : relier chaque ilot au plan ou a la composante ; sinon croitre depuis la composante
    vector<Node> path;int got=-1,kk=-1;size_t from=0;
    if(planes){size_t a=0;while(a<m&&in[a])a++;from=a;cellsOf(a);vector<u32> mk1;for(u32 q:comp)if(!tg[q]){tg[q]=1;mk1.push_back(q);}
      if(T.dead.empty())T.dead.assign(m,0);if(!T.dead[a]){for(int k:T.cls){got=astar(n,k,cells[a],planes,{},pres,path);if(got!=-1){kk=k;break;}}if(got==-1)T.dead[a]=1;}
      for(u32 q:mk1)tg[q]=0; in[a]=1;left--; if(got==-1){all=false;continue;}
      comp.insert(comp.end(),cells[a].begin(),cells[a].end());
    } else {vector<u32> mk1;vector<array<f32,4>> bx;for(size_t a=0;a<m;a++)if(!in[a]){cellsOf(a);array<f32,4> B{1e9,1e9,-1e9,-1e9};for(u32 q:cells[a]){if(!tg[q]){tg[q]=a+1;mk1.push_back(q);}size_t z=q%LS;f32 j=z/NX,i=z%NX;B[0]=min(B[0],i);B[1]=min(B[1],j);B[2]=max(B[2],i);B[3]=max(B[3],j);}bx.push_back(B);}
      if(T.dead.empty())T.dead.assign(1,0);if(!T.dead[0]){for(size_t z=T.kmin;z<T.cls.size();z++){int k=T.cls[z];got=astar(n,k,comp,0,bx,pres,path);if(got!=-1){kk=k;break;}else if(z+1<T.cls.size())T.kmin=z+1;}if(got==-1)T.dead[0]=1;}
      for(u32 q:mk1)tg[q]=0; if(got==-1){all=false;break;} in[got]=1;left--;comp.insert(comp.end(),cells[got].begin(),cells[got].end());}
    smooth(n,kk,path,softsmooth);
    for(size_t a=0;a+1<path.size();a++){Node&u=path[a],&v=path[a+1];if(u.l!=v.l){Pt c{cx(u.i),cy(u.j)};bool dup=false;for(auto&w:r.v)if(hypotf(w.c.x-c.x,w.c.y-c.y)<1e-4)dup=true;if(!dup)r.v.push_back({c});for(int l=0;l<NL;l++)comp.push_back(ID(l,u.i,u.j));}
      else{int dx=(v.i>u.i)-(v.i<u.i),dy=(v.j>u.j)-(v.j<u.j),mm=max(abs(v.i-u.i),abs(v.j-u.j));int t0=0,kc=-2;
        for(int t=0;t<=mm;t++){size_t q=ID(u.l,u.i+dx*t,u.j+dy*t);comp.push_back(q);int c=clsAt(n,kk,q);if(c<0)c=T.necks.empty()?kk:T.necks.back();
          if(t==0)kc=c;else if(c!=kc||t==mm){int te=(c!=kc)?(c==kk&&kc!=kk?t:t-1):t;if(te<t0)te=t0;if(te>t0||mm==0)r.s.push_back({u.l,{cx(u.i+dx*t0),cy(u.j+dy*t0)},{cx(u.i+dx*te),cy(u.j+dy*te)},C[kc].h,C[kc].c});
              if(c!=kc){t0=te;kc=c;if(t==mm&&t>t0)r.s.push_back({u.l,{cx(u.i+dx*t0),cy(u.j+dy*t0)},{cx(v.i),cy(v.j)},C[kc].h,C[kc].c});}}}}}
  }
  r.ok=true;r.failed=!all;return all;}
long conflicts(int n,bool addhist){Route&r=R[n];long c=0;int k0=0;
  for(auto&s:r.s){int k=0;f32 b=1e9;for(size_t z=0;z<C.size();z++)if(fabsf(C[z].h-s.h)<b){b=fabsf(C[z].h-s.h);k=z;}
    int i0=lroundf((s.a.x-X0)/P),j0=lroundf((s.a.y-Y0)/P),i1=lroundf((s.b.x-X0)/P),j1=lroundf((s.b.y-Y0)/P),dx=(i1>i0)-(i1<i0),dy=(j1>j0)-(j1<j0),m=max(abs(i1-i0),abs(j1-j0));
    for(int t=0;t<=m;t++){size_t q=ID(s.l,i0+dx*t,j0+dy*t);if(occ[k][q]>1){c++;if(addhist&&hist[q]<4000)hist[q]++;}}}
  for(auto&v:r.v){size_t q=ID(0,lroundf((v.c.x-X0)/P),lroundf((v.c.y-Y0)/P));if(occvia[q]>1){c+=5;if(addhist&&histv[q]<4000)histv[q]++;}}
  return c;}
#include <csignal>
static volatile sig_atomic_t g_stop=0;static void onterm(int){g_stop=1;}
int main(int argc,char**argv){signal(SIGTERM,onterm);signal(SIGINT,onterm);
  FILE*f=fopen(argv[1],"r");char t[64];if(argc>3)maxIter=atoi(argv[3]);
  auto rdp=[&](int n){vector<Pt> v(n);for(auto&q:v)if(fscanf(f,"%f %f",&q.x,&q.y)!=2)exit(2);return v;};
  while(fscanf(f,"%63s",t)==1){string s=t;
    if(s=="GRID"){if(fscanf(f,"%f %f %f %d %d %d",&P,&X0,&Y0,&NX,&NY,&NL)!=6)return 2;LS=(size_t)NX*NY;layCost.assign(NL,1);}
    else if(s=="RULE"){if(fscanf(f,"%f %f %f %f %f %f %f",&edgeClr,&holeClr,&h2h,&viaR,&viaH,&viaClr,&viaCost)!=7)return 2;}
    else if(s=="LAY"){for(auto&q:layCost)if(fscanf(f,"%f",&q)!=1)return 2;}
    else if(s=="CLS"){Cls c;if(fscanf(f,"%f %f",&c.h,&c.c)!=2)return 2;C.push_back(c);}
    else if(s=="CAP"){Shape q;q.kind=0;q.p.resize(2);if(fscanf(f,"%u %d %f %f %d %f %f %f %f",&q.mask,&q.net,&q.r,&q.clr,&q.flags,&q.p[0].x,&q.p[0].y,&q.p[1].x,&q.p[1].y)!=9)return 2;S.push_back(q);}
    else if(s=="POL"){Shape q;q.kind=1;int n;if(fscanf(f,"%u %d %f %d %d",&q.mask,&q.net,&q.clr,&q.flags,&n)!=5)return 2;q.r=0;q.p=rdp(n);S.push_back(q);}
    else if(s=="KO"){Shape q;q.kind=1;int n;if(fscanf(f,"%u %d %d",&q.mask,&q.flags,&n)!=3)return 2;q.net=-1;q.r=0;q.clr=0;q.p=rdp(n);KO.push_back(q);}
    else if(s=="PLANE"){Shape q;q.kind=1;int l,n;if(fscanf(f,"%d %d %d",&q.net,&l,&n)!=3)return 2;q.mask=1u<<l;q.r=0;q.clr=0;q.flags=0;q.p=rdp(n);PLN.push_back(q);}
    else if(s=="HOLE"){Hole h;if(fscanf(f,"%f %f %f %d",&h.x,&h.y,&h.r,&h.net)!=4)return 2;H.push_back(h);}
    else if(s=="EDGE"){int n;if(fscanf(f,"%d",&n)!=1)return 2;E=rdp(n);}
    else if(s=="EHOLE"){int n;if(fscanf(f,"%d",&n)!=1)return 2;Eh.push_back(rdp(n));}
    else if(s=="NECK"){int id,m;f32 r;if(fscanf(f,"%d %f %d",&id,&r,&m)!=3)return 2;vector<int> v(m);for(auto&q:v)if(fscanf(f,"%d",&q)!=1)return 2;for(auto&n:N)if(n.id==id){n.necks=v;n.neckR=r;}}
    else if(s=="NET"){Net n;int nc,ni;char nm[512];if(fscanf(f,"%d %f %f %f %d",&n.id,&n.prio,&n.vR,&n.vH,&nc)!=5)return 2;n.cls.resize(nc);for(auto&q:n.cls)if(fscanf(f,"%d",&q)!=1)return 2;if(fscanf(f,"%d",&ni)!=1)return 2;for(int a=0;a<ni;a++){Island I;int ns;if(fscanf(f,"%u %d",&I.plane,&ns)!=2)return 2;I.sh.resize(ns);for(auto&q:I.sh)if(fscanf(f,"%d",&q)!=1)return 2;n.isl.push_back(I);}if(fscanf(f,"%511s",nm)!=1)return 2;n.name=nm;N.push_back(n);}
    else {fprintf(stderr,"? %s\n",t);return 2;}}
  fclose(f);size_t T=LS*NL;auto t0=chrono::steady_clock::now();auto el=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
  fprintf(stderr,"grille %d x %d x %d (%.1f M), %zu formes, %zu trous, %zu nets, %zu classes\n",NX,NY,NL,T/1e6,S.size(),H.size(),N.size(),C.size());
  hard.assign(C.size(),vector<i32>(T,0));hardvia.assign(LS,0);noVia.assign(LS,0);occ.assign(C.size(),vector<u16>(T,0));occvia.assign(LS,0);hist.assign(T,0);histv.assign(LS,0);scratch.assign(T,0);
  G.assign(T,0);seen.assign(T,0);done_.assign(T,0);tg.assign(T,0);par.assign(T,0);
  for(size_t k=0;k<C.size();k++){auto&h=hard[k];
    for(auto&s:S)for(int l=0;l<NL;l++)if((s.mask>>l)&1)raster(s,C[k].h+max(C[k].c,s.clr),[&](int i,int j){mk(h[ID(l,i,j)],s.net);});
    for(auto&q:H){Shape s{0,0,q.net,q.r,0,{{q.x,q.y},{q.x,q.y}},0};for(int l=0;l<NL;l++)raster(s,C[k].h+holeClr,[&](int i,int j){mk(h[ID(l,i,j)],q.net);});}
    for(auto&s:KO)if(s.flags&1)for(int l=0;l<NL;l++)if((s.mask>>l)&1)raster(s,C[k].h,[&](int i,int j){h[ID(l,i,j)]=-1;});
    for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){f32 x=cx(i),y=cy(j);bool o=inpoly(E,x,y);for(auto&e:Eh)if(o&&inpoly(e,x,y))o=false;if(!o)for(int l=0;l<NL;l++)h[ID(l,i,j)]=-1;}
    auto edge=[&](vector<Pt>&e){for(size_t a=0,b=e.size()-1;a<e.size();b=a++){Shape s{0,0,-1,0,0,{e[b],e[a]},0};raster(s,C[k].h+edgeClr,[&](int i,int j){for(int l=0;l<NL;l++)h[ID(l,i,j)]=-1;});}};edge(E);for(auto&e:Eh)edge(e);}
  for(auto&s:S){raster(s,viaR+max(viaClr,s.clr),[&](int i,int j){mk(hardvia[ID(0,i,j)],s.net);});if(s.flags&1)raster(s,viaR+0.03f,[&](int i,int j){noVia[ID(0,i,j)]=1;});}
  for(auto&q:H){Shape s{0,0,q.net,q.r,0,{{q.x,q.y},{q.x,q.y}},0};raster(s,viaR+holeClr,[&](int i,int j){mk(hardvia[ID(0,i,j)],q.net);});raster(s,viaH+h2h,[&](int i,int j){noVia[ID(0,i,j)]=1;});}
  for(auto&s:KO)if(s.flags&2)raster(s,viaR,[&](int i,int j){noVia[ID(0,i,j)]=1;});
  for(int j=0;j<NY;j++)for(int i=0;i<NX;i++){bool o=inpoly(E,cx(i),cy(j));for(auto&e:Eh)if(o&&inpoly(e,cx(i),cy(j)))o=false;if(!o)noVia[ID(0,i,j)]=1;}
  auto edgev=[&](vector<Pt>&e){for(size_t a=0,b=e.size()-1;a<e.size();b=a++){Shape s{0,0,-1,0,0,{e[b],e[a]},0};raster(s,viaR+edgeClr,[&](int i,int j){noVia[ID(0,i,j)]=1;});}};edgev(E);for(auto&e:Eh)edgev(e);
  for(auto&s:PLN){auto&v=PM[s.net];if(v.empty())v.assign(LS,0);raster(s,0.0f,[&](int i,int j){v[ID(0,i,j)]|=(u8)s.mask;});}
  fprintf(stderr,"obstacles %.1f s\n",el());
  R.resize(N.size());vector<int> ord(N.size());for(size_t i=0;i<ord.size();i++)ord[i]=i;stable_sort(ord.begin(),ord.end(),[&](int a,int b){return N[a].prio<N[b].prio;});
  f32 pres=0.6;long best=1000000000000L,bestS=1000000000000L;int stag=0,restarts=0,maxRestart=getenv("RELANCES")?atoi(getenv("RELANCES")):8;vector<Route> BR;bool seeded=false;
  if(argc>4){ // reprise d'un routage precedent (pistes souples)
    FILE*g=fopen(argv[4],"r");char c[8];vector<int> idx(200000,-1);for(size_t n=0;n<N.size();n++)idx[N[n].id]=n;int cnt=0;
    while(g&&fscanf(g,"%7s",c)==1){if(c[0]=='T'){int l,id;f32 a,b,x,y,w;if(fscanf(g,"%d %f %f %f %f %f %d",&l,&a,&b,&x,&y,&w,&id)!=7)break;int n=idx[id];if(n<0)continue;int kk=0;f32 e=1e9;for(size_t z=0;z<C.size();z++)if(fabsf(2*C[z].h-w)<e){e=fabsf(2*C[z].h-w);kk=z;}R[n].s.push_back({l,{a,b},{x,y},C[kk].h,C[kk].c});R[n].ok=true;}
      else if(c[0]=='V'){f32 x,y,d,h;int id;if(fscanf(g,"%f %f %f %f %d",&x,&y,&d,&h,&id)!=5)break;int n=idx[id];if(n<0)continue;R[n].v.push_back({{x,y}});R[n].ok=true;}
      else {int id;char nm[512];if(fscanf(g,"%d %511s",&id,nm)!=2)break;int n=idx[id];if(n>=0){R[n]=Route();R[n].failed=true;R[n].ok=false;}}}
    if(g)fclose(g);for(size_t n=0;n<N.size();n++)if(R[n].failed)R[n]=Route();for(size_t n=0;n<N.size();n++)if(R[n].ok){stamp(n);cnt++;}seeded=true;pres=3;fprintf(stderr,"reprise : %d nets deja routes\n",cnt);}
  for(int it=0;it<maxIter&&!g_stop;it++){int rr=0,fl=0;for(int n:ord){if((it>0||(seeded&&R[n].ok))&&conflicts(n,false)==0&&!R[n].failed)continue;if(it>0&&R[n].failed&&conflicts(n,false)==0)continue;rip(n);bool ok=routeNet(n,pres,it>0);stamp(n);rr++;if(!ok)fl++;}
    long c=0;int nc=0,nf=0;for(int n:ord){long q=conflicts(n,true);c+=q;nc+=q>0;nf+=R[n].failed;}
    fprintf(stderr,"passe %2d : %3d nets repris, %3d en conflit (%ld), %d sans chemin, %.1f s\n",it,rr,nc,c,nf,el());if(it==0)for(int n:ord)if(R[n].failed)fprintf(stderr,"   sans chemin : %s (%zu ilots)\n",N[n].name.c_str(),N[n].isl.size());fflush(stderr);if(nf*100000L+nc*1000L+c<bestS){bestS=nf*100000L+nc*1000L+c;BR=R;}if(nc==0)break;if(c<best*0.97){best=c;stag=0;}else if(++stag>=4){if(++restarts>maxRestart)break;pres=1.2f*(1+restarts%3);stag=0;best=1000000000;
      // reprise douce : les nets en conflit passent devant, et leurs voisins immediats sont liberes par le cout redevenu faible
      vector<int> a,z;for(int n:ord)(conflicts(n,false)>0?a:z).push_back(n);if(restarts&1)reverse(a.begin(),a.end());ord=a;ord.insert(ord.end(),z.begin(),z.end());fprintf(stderr,"   -- relance %d\n",restarts);continue;}pres=min(pres*1.5f,4000.f);}
  if(!BR.empty()){long c=0;int nc=0,nf=0;for(int n:ord){long q=conflicts(n,false);c+=q;nc+=q>0;nf+=R[n].failed;}if(bestS<nf*100000L+nc*1000L+c){for(size_t n=0;n<N.size();n++)rip(n);R=BR;for(auto&r:R){r.st.clear();r.stv.clear();}for(size_t n=0;n<N.size();n++)if(R[n].ok)stamp(n);fprintf(stderr,"retour au meilleur etat\n");}}
  for(int n:ord)if(conflicts(n,false)>0){fprintf(stderr,"conflit %s :",N[n].name.c_str());Route&r=R[n];int z=0;for(auto&s:r.s){int k=0;f32 b=1e9;for(size_t q=0;q<C.size();q++)if(fabsf(C[q].h-s.h)<b){b=fabsf(C[q].h-s.h);k=q;}
      int i0=lroundf((s.a.x-X0)/P),j0=lroundf((s.a.y-Y0)/P),i1=lroundf((s.b.x-X0)/P),j1=lroundf((s.b.y-Y0)/P),dx=(i1>i0)-(i1<i0),dy=(j1>j0)-(j1<j0),m=max(abs(i1-i0),abs(j1-j0));bool in=false;for(int t=0;t<=m;t++){bool cf=occ[k][ID(s.l,i0+dx*t,j0+dy*t)]>1;if(cf&&!in&&z++<8)fprintf(stderr," [%d] %.2f;%.2f",s.l,cx(i0+dx*t),cy(j0+dy*t));in=cf;}}
      for(auto&v:r.v)if(occvia[ID(0,lroundf((v.c.x-X0)/P),lroundf((v.c.y-Y0)/P))]>1&&z++<8)fprintf(stderr," via %.2f;%.2f",v.c.x,v.c.y);fprintf(stderr,"\n");}
  // mise en regle finale : un net en conflit est repris avec les autres comme obstacles durs, sinon abandonne
  for(int n:ord)if(conflicts(n,false)>0){rip(n);bool ok=routeNet(n,1e5,true);stamp(n);if(conflicts(n,false)>0){rip(n);R[n].failed=true;fprintf(stderr,"abandon %s\n",N[n].name.c_str());}else R[n].failed=!ok;}
  FILE*o=fopen(argv[2],"w");f32 len=0;int nv=0,nf=0;for(size_t n=0;n<N.size();n++){Route&r=R[n];for(auto&s:r.s){fprintf(o,"T %d %.4f %.4f %.4f %.4f %.4f %d\n",s.l,s.a.x,s.a.y,s.b.x,s.b.y,2*s.h,N[n].id);len+=hypotf(s.a.x-s.b.x,s.a.y-s.b.y);}for(auto&v:r.v){fprintf(o,"V %.4f %.4f %.4f %.4f %d\n",v.c.x,v.c.y,2*N[n].vR,2*N[n].vH,N[n].id);nv++;}if(r.failed||!r.ok){fprintf(o,"F %d %s\n",N[n].id,N[n].name.c_str());nf++;}}
  fclose(o);fprintf(stderr,"fini : %.0f mm de pistes, %d vias, %d nets incomplets, %.1f s\n",len,nv,nf,el());return 0;}
