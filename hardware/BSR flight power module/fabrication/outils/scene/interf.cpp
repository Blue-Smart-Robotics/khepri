// interf : profondeur d'interpenetration entre pieces (maillages fermes). usage : interf scene.bin seuil sortie.txt [threads=2]
// scene.bin : i32 n ; pour chaque piece : i32 groupe, i32 ntri, ntri*9 f32
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <algorithm>
#include <thread>
#include <mutex>
#include <atomic>
using namespace std;typedef float f;struct V{f x,y,z;V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator*(f s)const{return{x*s,y*s,z*s};}f dot(V b)const{return x*b.x+y*b.y+z*b.z;}V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}};
struct T{V a,b,c;};struct B{V lo,hi;void add(V p){lo.x=min(lo.x,p.x);lo.y=min(lo.y,p.y);lo.z=min(lo.z,p.z);hi.x=max(hi.x,p.x);hi.y=max(hi.y,p.y);hi.z=max(hi.z,p.z);}};B E(){return{{1e9,1e9,1e9},{-1e9,-1e9,-1e9}};}
struct Nd{B b;int l,r,s,e;};struct Part{int g;vector<T> t;vector<Nd> n;B b;};
int build(Part&P,int s,int e){Nd d;d.b=E();for(int i=s;i<e;i++){d.b.add(P.t[i].a);d.b.add(P.t[i].b);d.b.add(P.t[i].c);}d.s=s;d.e=e;d.l=d.r=-1;int id=P.n.size();P.n.push_back(d);if(e-s>6){V w=d.b.hi-d.b.lo;int ax=w.x>w.y?(w.x>w.z?0:2):(w.y>w.z?1:2);int m=(s+e)/2;auto k=[&](const T&t){return ax==0?t.a.x+t.b.x+t.c.x:ax==1?t.a.y+t.b.y+t.c.y:t.a.z+t.b.z+t.c.z;};nth_element(P.t.begin()+s,P.t.begin()+m,P.t.begin()+e,[&](const T&a,const T&b){return k(a)<k(b);});int l=build(P,s,m),r=build(P,m,e);P.n[id].l=l;P.n[id].r=r;}return id;}
f d2box(const B&b,V p){f x=max(max(b.lo.x-p.x,p.x-b.hi.x),0.f),y=max(max(b.lo.y-p.y,p.y-b.hi.y),0.f),z=max(max(b.lo.z-p.z,p.z-b.hi.z),0.f);return x*x+y*y+z*z;}
f d2tri(const T&t,V p){V ab=t.b-t.a,ac=t.c-t.a,ap=p-t.a;f d1=ab.dot(ap),d2=ac.dot(ap);if(d1<=0&&d2<=0)return ap.dot(ap);V bp=p-t.b;f d3=ab.dot(bp),d4=ac.dot(bp);if(d3>=0&&d4<=d3)return bp.dot(bp);f vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){V q=ap-ab*(d1/(d1-d3));return q.dot(q);}V cp=p-t.c;f d5=ab.dot(cp),d6=ac.dot(cp);if(d6>=0&&d5<=d6)return cp.dot(cp);f vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){V q=ap-ac*(d2/(d2-d6));return q.dot(q);}f va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){f w=(d4-d3)/((d4-d3)+(d5-d6));V q=bp-(t.c-t.b)*w;return q.dot(q);}V n=ab.cross(ac);f nn=n.dot(n);if(nn<1e-20)return ap.dot(ap);f h=ap.dot(n);return h*h/nn;}
f dist2(const Part&P,V p,f best){int st[64],k=0;st[k++]=0;while(k){const Nd&d=P.n[st[--k]];if(d2box(d.b,p)>=best)continue;if(d.l<0){for(int i=d.s;i<d.e;i++)best=min(best,d2tri(P.t[i],p));}else{f a=d2box(P.n[d.l].b,p),b=d2box(P.n[d.r].b,p);if(a<b){st[k++]=d.r;st[k++]=d.l;}else{st[k++]=d.l;st[k++]=d.r;}}}return best;}
bool rbox(const B&b,V o,V iv){f t0=0,t1=1e9;f a=(b.lo.x-o.x)*iv.x,c=(b.hi.x-o.x)*iv.x;t0=max(t0,min(a,c));t1=min(t1,max(a,c));a=(b.lo.y-o.y)*iv.y;c=(b.hi.y-o.y)*iv.y;t0=max(t0,min(a,c));t1=min(t1,max(a,c));a=(b.lo.z-o.z)*iv.z;c=(b.hi.z-o.z)*iv.z;t0=max(t0,min(a,c));t1=min(t1,max(a,c));return t0<=t1;}
int cross(const Part&P,V o,V d){V iv{1/d.x,1/d.y,1/d.z};int st[64],k=0,n=0;st[k++]=0;while(k){const Nd&q=P.n[st[--k]];if(!rbox(q.b,o,iv))continue;if(q.l<0){for(int i=q.s;i<q.e;i++){const T&t=P.t[i];V e1=t.b-t.a,e2=t.c-t.a,h=d.cross(e2);f a=e1.dot(h);if(fabsf(a)<1e-12)continue;f g=1/a;V s=o-t.a;f u=g*s.dot(h);if(u<0||u>1)continue;V r=s.cross(e1);f v=g*d.dot(r);if(v<0||u+v>1)continue;if(g*e2.dot(r)>0)n++;}}else{st[k++]=q.l;st[k++]=q.r;}}return n;}
bool inside(const Part&P,V p){static const V D[3]={{0.5773f,0.4129f,0.7043f},{-0.8271f,0.3541f,0.4366f},{0.1217f,-0.9133f,0.3887f}};int c=0;for(auto&d:D)c+=cross(P,p,d)&1;return c>=2;}
int main(int c,char**v){FILE*F=fopen(v[1],"rb");int n;if(fread(&n,4,1,F)!=1)return 1;vector<Part> P(n);for(auto&p:P){int m;if(fread(&p.g,4,1,F)!=1||fread(&m,4,1,F)!=1)return 1;p.t.resize(m);if(fread(p.t.data(),36,m,F)!=(size_t)m)return 1;p.b=E();for(auto&t:p.t){p.b.add(t.a);p.b.add(t.b);p.b.add(t.c);}if(m)build(p,0,m);}fclose(F);f thr=atof(v[2]);int nt=c>4?atoi(v[4]):2;
  vector<pair<int,int>> Q;for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){if(P[i].g>=0&&P[i].g==P[j].g)continue;auto&a=P[i].b;auto&b=P[j].b;if(a.lo.x>b.hi.x-thr||b.lo.x>a.hi.x-thr||a.lo.y>b.hi.y-thr||b.lo.y>a.hi.y-thr||a.lo.z>b.hi.z-thr||b.lo.z>a.hi.z-thr)continue;if(P[i].t.empty()||P[j].t.empty())continue;Q.push_back({i,j});}
  fprintf(stderr,"%d pieces, %zu paires de boites\n",n,Q.size());FILE*O=fopen(v[3],"w");mutex mu;atomic<size_t> ix{0};
  auto work=[&]{while(true){size_t q=ix++;if(q>=Q.size())break;auto[i,j]=Q[q];f best=0;V bp{0,0,0};int cnt=0;V lo{1e9,1e9,1e9},hi{-1e9,-1e9,-1e9};
      for(int s=0;s<2;s++){const Part&A=P[s?j:i],&Bp=P[s?i:j];B bb=Bp.b;vector<int> st{0};vector<T> S;
        while(!st.empty()){int k=st.back();st.pop_back();const Nd&d=A.n[k];if(d.b.lo.x>bb.hi.x||d.b.hi.x<bb.lo.x||d.b.lo.y>bb.hi.y||d.b.hi.y<bb.lo.y||d.b.lo.z>bb.hi.z||d.b.hi.z<bb.lo.z)continue;
          if(d.l>=0){V cc=(d.b.lo+d.b.hi)*0.5f,hh=(d.b.hi-d.b.lo)*0.5f;f rr=sqrtf(hh.dot(hh));f dc=sqrtf(dist2(Bp,cc,1e9));if(dc>rr*1.001f&&!inside(Bp,cc))continue;if(dc+rr<max(best,thr))continue;st.push_back(d.l);st.push_back(d.r);continue;}
          for(int z=d.s;z<d.e;z++){S.clear();S.push_back(A.t[z]);while(!S.empty()){T t=S.back();S.pop_back();V cc=(t.a+t.b+t.c)*(1.f/3);
              f xl=min(t.a.x,min(t.b.x,t.c.x)),xh=max(t.a.x,max(t.b.x,t.c.x)),yl=min(t.a.y,min(t.b.y,t.c.y)),yh=max(t.a.y,max(t.b.y,t.c.y)),zl=min(t.a.z,min(t.b.z,t.c.z)),zh=max(t.a.z,max(t.b.z,t.c.z));
              if(xl>bb.hi.x||xh<bb.lo.x||yl>bb.hi.y||yh<bb.lo.y||zl>bb.hi.z||zh<bb.lo.z)continue;
              f rr=sqrtf(max((t.a-cc).dot(t.a-cc),max((t.b-cc).dot(t.b-cc),(t.c-cc).dot(t.c-cc))));f dc=sqrtf(dist2(Bp,cc,1e9));
              if(dc+rr<max(best,thr))continue;bool in=false;if(dc>thr||dc>rr){in=inside(Bp,cc);if(dc>rr*1.001f&&!in)continue;}
              if(in&&dc>thr){cnt++;lo.x=min(lo.x,cc.x);lo.y=min(lo.y,cc.y);lo.z=min(lo.z,cc.z);hi.x=max(hi.x,cc.x);hi.y=max(hi.y,cc.y);hi.z=max(hi.z,cc.z);if(dc>best){best=dc;bp=cc;}}
              if(rr<0.2f)continue;V ab=(t.a+t.b)*0.5f,bc=(t.b+t.c)*0.5f,ca=(t.c+t.a)*0.5f;f la=(t.a-t.b).dot(t.a-t.b),lb=(t.b-t.c).dot(t.b-t.c),lc=(t.c-t.a).dot(t.c-t.a);
              if(la>=lb&&la>=lc){S.push_back({t.a,ab,t.c});S.push_back({ab,t.b,t.c});}else if(lb>=lc){S.push_back({t.b,bc,t.a});S.push_back({bc,t.c,t.a});}else{S.push_back({t.c,ca,t.b});S.push_back({ca,t.a,t.b});}}}}}
      if(best>0){lock_guard<mutex> g(mu);fprintf(O,"%d %d %.3f %.2f %.2f %.2f %d %.2f %.2f %.2f %.2f %.2f %.2f\n",i,j,best,bp.x,bp.y,bp.z,cnt,lo.x,lo.y,lo.z,hi.x,hi.y,hi.z);fflush(O);}}};
  vector<thread> W;for(int k=0;k<nt;k++)W.emplace_back(work);for(auto&w:W)w.join();fclose(O);return 0;}
