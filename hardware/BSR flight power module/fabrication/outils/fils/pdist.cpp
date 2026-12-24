// pdist scene.bin points.bin sortie.bin : distance au triangle le plus proche et numero de piece. points : i32 n, n*3 f32. sortie : n*(f32 d, i32 piece)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <thread>
using namespace std;typedef float f;struct V{f x,y,z;V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator*(f s)const{return{x*s,y*s,z*s};}f dot(V b)const{return x*b.x+y*b.y+z*b.z;}V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}};
struct T{V a,b,c;int p;};struct Nd{V lo,hi;int l,r,s,e;};vector<T> t;vector<Nd> N;
int build(int s,int e){Nd d;d.lo={1e9,1e9,1e9};d.hi={-1e9,-1e9,-1e9};for(int i=s;i<e;i++)for(V p:{t[i].a,t[i].b,t[i].c}){d.lo.x=min(d.lo.x,p.x);d.lo.y=min(d.lo.y,p.y);d.lo.z=min(d.lo.z,p.z);d.hi.x=max(d.hi.x,p.x);d.hi.y=max(d.hi.y,p.y);d.hi.z=max(d.hi.z,p.z);}d.s=s;d.e=e;d.l=d.r=-1;int id=N.size();N.push_back(d);if(e-s>6){V w=d.hi-d.lo;int ax=w.x>w.y?(w.x>w.z?0:2):(w.y>w.z?1:2);int m=(s+e)/2;auto k=[&](const T&t){return ax==0?t.a.x+t.b.x+t.c.x:ax==1?t.a.y+t.b.y+t.c.y:t.a.z+t.b.z+t.c.z;};nth_element(t.begin()+s,t.begin()+m,t.begin()+e,[&](const T&a,const T&b){return k(a)<k(b);});int l=build(s,m),r=build(m,e);N[id].l=l;N[id].r=r;}return id;}
f bx(const Nd&b,V p){f x=max(max(b.lo.x-p.x,p.x-b.hi.x),0.f),y=max(max(b.lo.y-p.y,p.y-b.hi.y),0.f),z=max(max(b.lo.z-p.z,p.z-b.hi.z),0.f);return x*x+y*y+z*z;}
f tr(const T&t,V p){V ab=t.b-t.a,ac=t.c-t.a,ap=p-t.a;f d1=ab.dot(ap),d2=ac.dot(ap);if(d1<=0&&d2<=0)return ap.dot(ap);V bp=p-t.b;f d3=ab.dot(bp),d4=ac.dot(bp);if(d3>=0&&d4<=d3)return bp.dot(bp);f vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){V q=ap-ab*(d1/(d1-d3));return q.dot(q);}V cp=p-t.c;f d5=ab.dot(cp),d6=ac.dot(cp);if(d6>=0&&d5<=d6)return cp.dot(cp);f vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){V q=ap-ac*(d2/(d2-d6));return q.dot(q);}f va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){f w=(d4-d3)/((d4-d3)+(d5-d6));V q=bp-(t.c-t.b)*w;return q.dot(q);}V n=ab.cross(ac);f nn=n.dot(n);if(nn<1e-20)return ap.dot(ap);f h=ap.dot(n);return h*h/nn;}
int main(int c,char**v){FILE*F=fopen(v[1],"rb");int n;if(fread(&n,4,1,F)!=1)return 1;for(int i=0;i<n;i++){int g,m;if(fread(&g,4,1,F)!=1||fread(&m,4,1,F)!=1)return 1;vector<f> b(9*m);if(fread(b.data(),36,m,F)!=(size_t)m)return 1;for(int k=0;k<m;k++){f*q=&b[9*k];t.push_back({{q[0],q[1],q[2]},{q[3],q[4],q[5]},{q[6],q[7],q[8]},i});}}fclose(F);build(0,t.size());
  F=fopen(v[2],"rb");int m;if(fread(&m,4,1,F)!=1)return 1;vector<V> P(m);if(fread(P.data(),12,m,F)!=(size_t)m)return 1;fclose(F);struct R{f d;int p;};vector<R> r(m);
  auto w=[&](int s){for(int i=s;i<m;i+=2){V p=P[i];f best=400;int bp=-1;int st[64],k=0;st[k++]=0;while(k){const Nd&d=N[st[--k]];if(bx(d,p)>=best)continue;if(d.l<0){for(int j=d.s;j<d.e;j++){f e=tr(t[j],p);if(e<best){best=e;bp=t[j].p;}}}else{f a=bx(N[d.l],p),b=bx(N[d.r],p);if(a<b){st[k++]=d.r;st[k++]=d.l;}else{st[k++]=d.l;st[k++]=d.r;}}}r[i]={sqrtf(best),bp};}};
  thread a(w,0),b(w,1);a.join();b.join();F=fopen(v[3],"wb");fwrite(r.data(),8,m,F);fclose(F);return 0;}
