// relax scene.bin fils.bin sortie.bin iterations : relaxation elastique de fils (pliage, contact avec les pieces et entre fils)
// scene : i32 n, {i32 g, i32 m, m*9 f32}. fils : i32 nw, {i32 n, f32 d, f32 Rmin, f32 marge, i32 groupe, n*(xyz f32, libre f32, ancre f32)}. sortie : les points dans le meme ordre
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <thread>
#include <unordered_map>
#include <functional>
using namespace std;typedef float f;
struct V{f x,y,z;V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator*(f s)const{return{x*s,y*s,z*s};}f dot(V b)const{return x*b.x+y*b.y+z*b.z;}V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}f n()const{return sqrtf(dot(*this));}};
struct T{V a,b,c,n;int p;};struct Nd{V lo,hi;int l,r,s,e;};vector<T> t;vector<Nd> N;
int build(int s,int e){Nd d;d.lo={1e9,1e9,1e9};d.hi={-1e9,-1e9,-1e9};for(int i=s;i<e;i++)for(V p:{t[i].a,t[i].b,t[i].c}){d.lo.x=min(d.lo.x,p.x);d.lo.y=min(d.lo.y,p.y);d.lo.z=min(d.lo.z,p.z);d.hi.x=max(d.hi.x,p.x);d.hi.y=max(d.hi.y,p.y);d.hi.z=max(d.hi.z,p.z);}d.s=s;d.e=e;d.l=d.r=-1;int id=N.size();N.push_back(d);if(e-s>6){V w=d.hi-d.lo;int ax=w.x>w.y?(w.x>w.z?0:2):(w.y>w.z?1:2);int m=(s+e)/2;auto k=[&](const T&t){return ax==0?t.a.x+t.b.x+t.c.x:ax==1?t.a.y+t.b.y+t.c.y:t.a.z+t.b.z+t.c.z;};nth_element(t.begin()+s,t.begin()+m,t.begin()+e,[&](const T&a,const T&b){return k(a)<k(b);});int l=build(s,m),r=build(m,e);N[id].l=l;N[id].r=r;}return id;}
f bx(const Nd&b,V p){f x=max(max(b.lo.x-p.x,p.x-b.hi.x),0.f),y=max(max(b.lo.y-p.y,p.y-b.hi.y),0.f),z=max(max(b.lo.z-p.z,p.z-b.hi.z),0.f);return x*x+y*y+z*z;}
V cp(const T&t,V p){V ab=t.b-t.a,ac=t.c-t.a,ap=p-t.a;f d1=ab.dot(ap),d2=ac.dot(ap);if(d1<=0&&d2<=0)return t.a;V bp=p-t.b;f d3=ab.dot(bp),d4=ac.dot(bp);if(d3>=0&&d4<=d3)return t.b;f vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return t.a+ab*(d1/(d1-d3));V q=p-t.c;f d5=ab.dot(q),d6=ac.dot(q);if(d6>=0&&d5<=d6)return t.c;f vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return t.a+ac*(d2/(d2-d6));f va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0)return t.b+(t.c-t.b)*((d4-d3)/((d4-d3)+(d5-d6)));f dn=1.f/(va+vb+vc);return t.a+ab*(vb*dn)+ac*(vc*dn);}
struct W{int s,n;f d,R,m;int g;};
int main(int c,char**av){FILE*F=fopen(av[1],"rb");int n;if(fread(&n,4,1,F)!=1)return 1;for(int i=0;i<n;i++){int g,m;if(fread(&g,4,1,F)!=1||fread(&m,4,1,F)!=1)return 1;vector<f> b(9*(size_t)m);if(fread(b.data(),36,m,F)!=(size_t)m)return 1;for(int k=0;k<m;k++){f*q=&b[9*k];T u{{q[0],q[1],q[2]},{q[3],q[4],q[5]},{q[6],q[7],q[8]},{},i};V w=(u.b-u.a).cross(u.c-u.a);f l=w.n();if(l<1e-9f)continue;u.n=w*(1/l);t.push_back(u);}}fclose(F);build(0,t.size());
  F=fopen(av[2],"rb");int nw;if(fread(&nw,4,1,F)!=1)return 1;vector<W> w(nw);vector<V> P,A;vector<f> L,K;vector<int> O;for(int i=0;i<nw;i++){int m;if(fread(&m,4,1,F)!=1||fread(&w[i].d,4,1,F)!=1||fread(&w[i].R,4,1,F)!=1||fread(&w[i].m,4,1,F)!=1||fread(&w[i].g,4,1,F)!=1)return 1;w[i].s=P.size();w[i].n=m;vector<f> b(5*m);if(fread(b.data(),20,m,F)!=(size_t)m)return 1;for(int k=0;k<m;k++){P.push_back({b[5*k],b[5*k+1],b[5*k+2]});L.push_back(b[5*k+3]);K.push_back(b[5*k+4]);O.push_back(i);}}fclose(F);A=P;
  int M=P.size(),IT=atoi(av[4]),NB=c>5?atoi(av[5]):10;double TT=c>6?atof(av[6]):0.1,KA=c>7?atof(av[7]):20;vector<vector<int>> C(M);vector<V> P0(M,V{1e9,1e9,1e9});vector<V> D(M);const f RC=1.4f;
  auto par=[&](function<void(int,int)> g){thread a(g,0,M/2),b(g,M/2,M);a.join();b.join();};
  auto cherche=[&](int i,f R){V p=P[i];auto&q=C[i];q.clear();f R2=R*R;int st[64],k=0;st[k++]=0;while(k){const Nd&d=N[st[--k]];if(bx(d,p)>R2)continue;if(d.l<0){for(int j=d.s;j<d.e;j++){V e=p-cp(t[j],p);if(e.dot(e)<R2)q.push_back(j);}}else{st[k++]=d.l;st[k++]=d.r;}}P0[i]=p;};
  for(int it=0;it<IT;it++){
    // 1. elastique : tension + flexion (longueur caracteristique 1,5 R) + ancre, resolution implicite pentadiagonale (LDLt)
    double mu=it<IT*0.4?NB*0.1:NB*0.1*pow(3000.0,(it-IT*0.4)/(IT*0.6));
    {static vector<double> a0,a1,a2,X;for(int q=0;q<nw;q++){W&u=w[q];int m=u.n;V*p=&P[u.s];f*l=&L[u.s];double h=0;for(int i=1;i<m;i++)h+=(p[i]-p[i-1]).n();h/=(m-1);double t1=TT/h,lam=1.5*u.R,b=lam*lam/(h*h*h);
      a0.assign(m,0);a1.assign(m,0);a2.assign(m,0);X.assign(3*m,0);
      for(int i=0;i+1<m;i++){a0[i]+=t1;a0[i+1]+=t1;a1[i]-=t1;}
      for(int i=1;i+1<m;i++){a0[i-1]+=b;a0[i]+=4*b;a0[i+1]+=b;a1[i-1]-=2*b;a1[i]-=2*b;a2[i-1]+=b;}
      for(int i=0;i<m;i++){double wm=l[i]>0?mu:1e9,wa=l[i]>0?K[u.s+i]*KA:0;a0[i]+=wm+wa;V y=p[i],A0=A[u.s+i];X[3*i]=wm*y.x+wa*A0.x;X[3*i+1]=wm*y.y+wa*A0.y;X[3*i+2]=wm*y.z+wa*A0.z;}
      for(int i=0;i<m;i++){ // factorisation + descente
        if(i+1<m){double g=a1[i]/a0[i];a0[i+1]-=g*a1[i];if(i+2<m){a1[i+1]-=g*a2[i];}for(int k=0;k<3;k++)X[3*(i+1)+k]-=g*X[3*i+k];a1[i]=g;}
        if(i+2<m){double g=a2[i]/a0[i];a0[i+2]-=g*a2[i];for(int k=0;k<3;k++)X[3*(i+2)+k]-=g*X[3*i+k];a2[i]=g;}}
      for(int i=m-1;i>=0;i--)for(int k=0;k<3;k++){double v=X[3*i+k]/a0[i];if(i+1<m)v-=a1[i]*X[3*(i+1)+k];if(i+2<m)v-=a2[i]*X[3*(i+2)+k];X[3*i+k]=v;}
      for(int i=0;i<m;i++)if(l[i]>0){V d{(f)X[3*i]-p[i].x,(f)X[3*i+1]-p[i].y,(f)X[3*i+2]-p[i].z};f dn=d.n();if(dn>0.4f)d=d*(0.4f/dn);p[i]=p[i]+d;}
      // pas constant le long du fil (evite les points de rebroussement)
      double hh=0;for(int i=1;i<m;i++)hh+=(p[i]-p[i-1]).n();hh/=(m-1);for(int k=0;k<14;k++)for(int ii=0;ii+1<m;ii++){int i=(k&1)?m-2-ii:ii;V e=p[i+1]-p[i];f d=e.n();if(d<1e-6f)continue;f a=l[i]>0?1:0,b2=l[i+1]>0?1:0;if(a+b2==0)continue;V g=e*(f)((d-hh)/d/(a+b2)*0.9);if(a>0)p[i]=p[i]+g;if(b2>0)p[i+1]=p[i+1]-g;}}}
    // 2. contacts avec les pieces
    par([&](int a,int b){for(int i=a;i<b;i++){D[i]={0,0,0};if(L[i]<0.9f)continue;W&u=w[O[i]];f R=u.d/2+u.m;V e=P[i]-P0[i];if(e.dot(e)>0.36f*RC*RC)cherche(i,R+RC);
        for(int r=0;r<3;r++){V p=P[i]+D[i];f best=1e9;V bq{0,0,0},bn{0,0,0};f bd=0;for(int j:C[i]){V q=cp(t[j],p);V g=p-q;f dd=g.dot(g);if(dd<best-1e-5f||(dd<best+1e-5f&&fabsf(g.dot(t[j].n))>bd)){best=min(best,dd);bq=q;bn=t[j].n;bd=fabsf(g.dot(t[j].n));}}if(best>1e8)break;f d=sqrtf(best);V g=p-bq;bool in=g.dot(bn)<0;if(in){D[i]=D[i]+(d>1e-4f?g*(-1/d):bn)*min(d+R,0.35f);}else if(d<R){D[i]=D[i]+(d>1e-4f?g*(1/d):bn)*min(R-d,0.35f);}else break;}}});
    for(int i=0;i<M;i++)P[i]=P[i]+D[i]*(it<20?0.5f:0.9f);
    // 3. contacts entre fils
    {const f cs=2.6f;unordered_map<long long,vector<int>> H;H.reserve(M);auto key=[&](int x,int y,int z){return ((long long)(x+4096)<<42)|((long long)(y+4096)<<21)|(long long)(z+4096);};for(int i=0;i<M;i++)H[key(floorf(P[i].x/cs),floorf(P[i].y/cs),floorf(P[i].z/cs))].push_back(i);
      par([&](int a,int b){for(int i=a;i<b;i++){D[i]={0,0,0};if(L[i]<=0)continue;int x=floorf(P[i].x/cs),y=floorf(P[i].y/cs),z=floorf(P[i].z/cs);W&u=w[O[i]];int cnt=0;for(int X=-1;X<=1;X++)for(int Y=-1;Y<=1;Y++)for(int Z=-1;Z<=1;Z++){auto h=H.find(key(x+X,y+Y,z+Z));if(h==H.end())continue;for(int j:h->second){W&k=w[O[j]];f R;if(O[j]==O[i]){if(abs(i-j)*0.6f<3.2f*u.d)continue;R=u.d;}else R=(u.d+k.d)/2+0.02f;V e=P[i]-P[j];f d2=e.dot(e);if(d2>=R*R)continue;f d=sqrtf(d2);V g=d>1e-4f?e*(1/d):V{(f)((O[i]*7%3)-1),(f)((O[i]*5%3)-1),1};D[i]=D[i]+g*((R-d)*(L[j]>0?0.5f:1.f));cnt++;}}if(cnt>2)D[i]=D[i]*(2.f/cnt);f l=D[i].n();if(l>0.3f)D[i]=D[i]*(0.3f/l);}});
      for(int i=0;i<M;i++)P[i]=P[i]+D[i]*0.6f;}
  }
  F=fopen(av[3],"wb");fwrite(P.data(),12,M,F);fclose(F);return 0;}
