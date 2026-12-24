// kcable : champ de distance d'un ensemble de triangles sur grille + recherche de chemin de cable + lissage elastique.
// usage : kcable scene.bin requetes.txt sortie.txt
// scene.bin : f32 pas, x0,y0,z0 ; i32 nx,ny,nz ; i32 ntri ; ntri*9 f32
// requetes (une par ligne) :
//   CABLE nom r marge rmin  N  x y z dx dy dz  ...(N points de passage ; dx dy dz = direction imposee ou 0 0 0)  L0 L1 (longueurs droites aux deux bouts)
//   DIST x y z      -> distance libre
//   KEEP            -> le dernier cable devient obstacle
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <queue>
#include <string>
#include <algorithm>
#include <cstring>
#include <array>
#include <iostream>
#include <fstream>
#include <sstream>
using namespace std; typedef float f32; typedef int i32; typedef unsigned u32;
f32 P,O[3];i32 D[3];size_t N;vector<unsigned char> occ;vector<f32> dt;
inline size_t ID(int i,int j,int k){return ((size_t)k*D[1]+j)*D[0]+i;}
struct V{double x,y,z;V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}V operator*(double s)const{return{x*s,y*s,z*s};}double dot(V b)const{return x*b.x+y*b.y+z*b.z;}double n()const{return sqrt(dot(*this));}};
void mark(double x,double y,double z){int i=lround((x-O[0])/P),j=lround((y-O[1])/P),k=lround((z-O[2])/P);if(i>=0&&j>=0&&k>=0&&i<D[0]&&j<D[1]&&k<D[2])occ[ID(i,j,k)]=1;}
void tri(const f32*t){V a{t[0],t[1],t[2]},b{t[3],t[4],t[5]},c{t[6],t[7],t[8]};double la=(b-a).n(),lb=(c-a).n(),lc=(c-b).n();int n=max(1,(int)ceil(max(la,max(lb,lc))/(P*0.6)));
  for(int i=0;i<=n;i++)for(int j=0;j<=n-i;j++){double u=(double)i/n,v=(double)j/n;mark(a.x+u*(b.x-a.x)+v*(c.x-a.x),a.y+u*(b.y-a.y)+v*(c.y-a.y),a.z+u*(b.z-a.z)+v*(c.z-a.z));}}
void edt1(vector<f32>&f,int n,vector<f32>&d,vector<int>&v,vector<f32>&z){int k=0;v[0]=0;z[0]=-1e20f;z[1]=1e20f;for(int q=1;q<n;q++){f32 s=((f[q]+(f32)q*q)-(f[v[k]]+(f32)v[k]*v[k]))/(2.f*q-2.f*v[k]);while(s<=z[k]){k--;s=((f[q]+(f32)q*q)-(f[v[k]]+(f32)v[k]*v[k]))/(2.f*q-2.f*v[k]);}k++;v[k]=q;z[k]=s;z[k+1]=1e20f;}k=0;for(int q=0;q<n;q++){while(z[k+1]<q)k++;d[q]=(f32)(q-v[k])*(q-v[k])+f[v[k]];}}
void edt(){dt.assign(N,0);const f32 INF=1e8;for(size_t i=0;i<N;i++)dt[i]=occ[i]?0:INF;int M=max(D[0],max(D[1],D[2]));vector<f32> f(M),d(M),z(M+1);vector<int> v(M);
  for(int k=0;k<D[2];k++)for(int j=0;j<D[1];j++){for(int i=0;i<D[0];i++)f[i]=dt[ID(i,j,k)];edt1(f,D[0],d,v,z);for(int i=0;i<D[0];i++)dt[ID(i,j,k)]=d[i];}
  for(int k=0;k<D[2];k++)for(int i=0;i<D[0];i++){for(int j=0;j<D[1];j++)f[j]=dt[ID(i,j,k)];edt1(f,D[1],d,v,z);for(int j=0;j<D[1];j++)dt[ID(i,j,k)]=d[j];}
  for(int j=0;j<D[1];j++)for(int i=0;i<D[0];i++){for(int k=0;k<D[2];k++)f[k]=dt[ID(i,j,k)];edt1(f,D[2],d,v,z);for(int k=0;k<D[2];k++)dt[ID(i,j,k)]=d[k];}
  for(size_t i=0;i<N;i++)dt[i]=sqrtf(dt[i])*P;}
double dist(V p){double x=(p.x-O[0])/P,y=(p.y-O[1])/P,z=(p.z-O[2])/P;int i=floor(x),j=floor(y),k=floor(z);if(i<0||j<0||k<0||i>=D[0]-1||j>=D[1]-1||k>=D[2]-1)return 5;double a=x-i,b=y-j,c=z-k,s=0;for(int m=0;m<8;m++)s+=((m&1)?a:1-a)*((m&2)?b:1-b)*((m&4)?c:1-c)*dt[ID(i+(m&1),j+((m>>1)&1),k+((m>>2)&1))];return s;}
V grad(V p){double h=P*0.75;return V{dist({p.x+h,p.y,p.z})-dist({p.x-h,p.y,p.z}),dist({p.x,p.y+h,p.z})-dist({p.x,p.y-h,p.z}),dist({p.x,p.y,p.z+h})-dist({p.x,p.y,p.z-h})}*(1/(2*h));}
vector<f32> G;vector<u32> par;vector<u32> st;u32 stamp=0;
bool astar(V a,V b,double r,double mg,vector<V>&out){if(G.empty()){G.assign(N,0);par.assign(N,0);st.assign(N,0);}stamp+=2;auto cell=[&](V p){int i=min(max((int)lround((p.x-O[0])/P),0),D[0]-1),j=min(max((int)lround((p.y-O[1])/P),0),D[1]-1),k=min(max((int)lround((p.z-O[2])/P),0),D[2]-1);return ID(i,j,k);};
  size_t s=cell(a),g=cell(b);auto un=[&](size_t q){int k=q/((size_t)D[0]*D[1]);size_t m=q-(size_t)k*D[0]*D[1];int j=m/D[0],i=m%D[0];return array<int,3>{i,j,k};};auto gi=un(g);
  typedef pair<f32,u32> Q;priority_queue<Q,vector<Q>,greater<Q>> q;G[s]=0;st[s]=stamp;par[s]=s;q.push({0,(u32)s});
  while(!q.empty()){auto[f,u]=q.top();q.pop();if(st[u]==stamp+1)continue;st[u]=stamp+1;if(u==g)break;auto c=un(u);for(int m=0;m<27;m++){if(m==13)continue;int i=c[0]+m%3-1,j=c[1]+(m/3)%3-1,k=c[2]+m/9-1;if(i<0||j<0||k<0||i>=D[0]||j>=D[1]||k>=D[2])continue;size_t t=ID(i,j,k);if(st[t]==stamp+1)continue;double d=dt[t];if(d<r&&t!=g)continue;
      double l=sqrt((double)(abs(m%3-1)+abs((m/3)%3-1)+abs(m/9-1)))*P;double pen=d<r+mg?1+6*(r+mg-d)/mg:1;f32 ng=G[u]+(f32)(l*pen);if((st[t]!=stamp)||ng<G[t]){st[t]=stamp;G[t]=ng;par[t]=u;double hx=(i-gi[0])*P,hy=(j-gi[1])*P,hz=(k-gi[2])*P;q.push({ng+(f32)sqrt(hx*hx+hy*hy+hz*hz),(u32)t});}}}
  if(st[g]!=stamp+1)return false;vector<V> w;size_t u=g;while(true){auto c=un(u);w.push_back({O[0]+c[0]*P,O[1]+c[1]*P,O[2]+c[2]*P});if(u==s)break;u=par[u];}reverse(w.begin(),w.end());out.insert(out.end(),w.begin(),w.end());return true;}
vector<V> resample(const vector<V>&p,double h){vector<V> o{p[0]};double acc=0;for(size_t i=1;i<p.size();i++){V a=p[i-1],b=p[i];double l=(b-a).n();if(l<1e-9)continue;double t=h-acc;while(t<=l){o.push_back(a+(b-a)*(t/l));t+=h;}acc=l-(t-h);}if((o.back()-p.back()).n()>h*0.3)o.push_back(p.back());else o.back()=p.back();return o;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");if(fread(&P,4,1,f)!=1||fread(O,4,3,f)!=3||fread(D,4,3,f)!=3)return 1;i32 nt;if(fread(&nt,4,1,f)!=1)return 1;N=(size_t)D[0]*D[1]*D[2];occ.assign(N,0);vector<f32> t(9*65536);for(i32 a=0;a<nt;){int m=min(nt-a,65536);if(fread(t.data(),36,m,f)!=(size_t)m)return 1;for(int q=0;q<m;q++)tri(&t[9*q]);a+=m;}fclose(f);edt();fprintf(stderr,"grille %d x %d x %d, %d triangles\n",D[0],D[1],D[2],nt);
  ifstream in(v[2]);ofstream out(v[3]);string L;vector<V> last;double lastr=0;
  while(getline(in,L)){istringstream s(L);string k;s>>k;if(k=="DIST"){V p;s>>p.x>>p.y>>p.z;out<<"DIST "<<p.x<<" "<<p.y<<" "<<p.z<<" "<<dist(p)<<"\n";}
    else if(k=="KEEP"){for(auto&p:last){int R=ceil(lastr/P);int i0=lround((p.x-O[0])/P),j0=lround((p.y-O[1])/P),k0=lround((p.z-O[2])/P);for(int a=-R;a<=R;a++)for(int b=-R;b<=R;b++)for(int e=-R;e<=R;e++)if((a*a+b*b+e*e)*P*P<=lastr*lastr){int i=i0+a,j=j0+b,kk=k0+e;if(i>=0&&j>=0&&kk>=0&&i<D[0]&&j<D[1]&&kk<D[2])occ[ID(i,j,kk)]=1;}}edt();}
    else if(k=="CABLE"){string nm;double r,mg,rm;int n;s>>nm>>r>>mg>>rm>>n;vector<V> W(n),U(n);for(int i=0;i<n;i++)s>>W[i].x>>W[i].y>>W[i].z>>U[i].x>>U[i].y>>U[i].z;double L0,L1;s>>L0>>L1;
      vector<V> p{W[0]};bool ok=true;V a=W[0]+U[0]*L0,b=W[n-1]+U[n-1]*L1;p.push_back(a);for(int i=0;i+1<n&&ok;i++){V x=i==0?a:W[i],y=i+2==n?b:W[i+1];ok=astar(x,y,r,mg,p);if(!ok)fprintf(stderr,"%s : pas de chemin %d (libre %.2f -> %.2f)\n",nm.c_str(),i,dist(x),dist(y));}
      if(!ok){out<<"ECHEC "<<nm<<"\n";last.clear();continue;}p.push_back(W[n-1]);double h=0.8;p=resample(p,h);
      // bouts droits figes
      auto fixed=[&](const vector<V>&q,size_t i){double s0=0;for(size_t a=1;a<=i;a++)s0+=(q[a]-q[a-1]).n();if(s0<=L0+1e-6)return true;double s1=0;for(size_t a=q.size()-1;a>i;a--)s1+=(q[a]-q[a-1]).n();return s1<=L1+1e-6;};
      for(int it=0;it<1500;it++){vector<char> fx(p.size());if(it%25==0||it==0){p=resample(p,h);fx.assign(p.size(),0);}for(size_t i=0;i<p.size();i++)fx[i]=fixed(p,i);vector<V> q=p;
        for(size_t i=2;i+2<p.size();i++){if(fx[i])continue;V l=(p[i-1]+p[i+1])*0.5-p[i];V m=(p[i-1]+p[i+1])*4-(p[i-2]+p[i+2])-p[i]*6;V d=l*0.12+m*0.055;double e=dist(p[i]),w=r+mg;if(e<w){V g=grad(p[i]);double gn=g.n();if(gn>1e-6)d=d+g*((w-e)*0.55/gn);}double dn=d.n();if(dn>0.3)d=d*(0.3/dn);q[i]=p[i]+d;}p=q;}
      double len=0,dm=1e9,rc=1e9;V pm{0,0,0},pr{0,0,0};for(size_t i=1;i<p.size();i++)len+=(p[i]-p[i-1]).n();double s0=0;for(size_t i=1;i+1<p.size();i++){s0+=(p[i]-p[i-1]).n();if(!fixed(p,i)){double e=dist(p[i]);if(e<dm){dm=e;pm=p[i];}}V A=p[i]-p[i-1],B=p[i+1]-p[i];double ca=A.dot(B)/(A.n()*B.n());double an=acos(min(1.0,max(-1.0,ca)));if(an>1e-6){double R=0.5*(A.n()+B.n())/an;if(R<rc){rc=R;pr=p[i];}}}
      out<<"CABLE "<<nm<<" "<<p.size()<<" "<<len<<" "<<dm<<" "<<rc;for(auto&x:p)out<<" "<<x.x<<" "<<x.y<<" "<<x.z;out<<"\n";fprintf(stderr,"%-10s L %.0f mm, jeu mini %.2f (rayon %.2f) en %.1f;%.1f;%.1f, courbure mini %.1f en %.1f;%.1f;%.1f\n",nm.c_str(),len,dm,r,pm.x,pm.y,pm.z,rc,pr.x,pr.y,pr.z);last=p;lastr=r;}
  }return 0;}
