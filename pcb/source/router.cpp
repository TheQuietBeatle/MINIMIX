#include <bits/stdc++.h>
using namespace std;
// grid router: 2 layers, rip-up by restarting with failed nets first
struct Obj{int net,layer;double x0,y0,x1,y1,r;}; // capsule; layer 0 top 1 bottom 2 both
int W,H;double G=0.2,ox,oy;const double HT=.15,CL=.25,VR=.4;
vector<int> T[2],V;vector<char> bad[2],badV;
double dseg(double px,double py,const Obj&o){double dx=o.x1-o.x0,dy=o.y1-o.y0,l=dx*dx+dy*dy,t=l?((px-o.x0)*dx+(py-o.y0)*dy)/l:0;t=max(0.,min(1.,t));return hypot(px-o.x0-t*dx,py-o.y0-t*dy);}
void stampm(vector<int>&m,const Obj&o,double r){int a=max(0,(int)floor((min(o.x0,o.x1)-r-ox)/G)),b=min(W-1,(int)ceil((max(o.x0,o.x1)+r-ox)/G)),c=max(0,(int)floor((min(o.y0,o.y1)-r-oy)/G)),d=min(H-1,(int)ceil((max(o.y0,o.y1)+r-oy)/G));
 for(int y=c;y<=d;y++)for(int x=a;x<=b;x++)if(dseg(ox+x*G,oy+y*G,o)<r-1e-6){int&k=m[y*W+x];if(k==0)k=o.net;else if(k!=o.net)k=-1;}}
void stamp(const Obj&o){for(int l=0;l<2;l++)if(o.layer==2||o.layer==l)stampm(T[l],o,o.r+CL+HT);stampm(V,o,o.r+CL+VR);}
int main(){int np,nk,ne,nn;cin>>ox>>oy>>W>>H>>nn>>np;vector<Obj>pads(np);for(auto&p:pads)cin>>p.net>>p.x0>>p.y0>>p.x1>>p.y1>>p.r,p.layer=2;
 for(int l=0;l<2;l++)bad[l].assign(W*H,0);badV.assign(W*H,0);
 cin>>nk;for(int i=0;i<nk;i++){int l;double a,b,c,d;cin>>l>>a>>b>>c>>d;for(int y=0;y<H;y++)for(int x=0;x<W;x++){double px=ox+x*G,py=oy+y*G;
   auto in=[&](double m){return px>a-m&&px<c+m&&py>b-m&&py<d+m;};if(in(HT)){if(l==2||l==0)bad[0][y*W+x]=1;if(l==2||l==1)bad[1][y*W+x]=1;}if(in(VR))badV[y*W+x]=1;}}
 cin>>ne;vector<Obj>ed(ne);for(auto&e:ed)cin>>e.x0>>e.y0>>e.x1>>e.y1;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){double px=ox+x*G,py=oy+y*G,m=1e9;bool in=false;for(auto&e:ed){m=min(m,dseg(px,py,e));if((e.y0>py)!=(e.y1>py)&&px<(e.x1-e.x0)*(py-e.y0)/(e.y1-e.y0)+e.x0)in=!in;}
   if(!in||m<.5+HT)bad[0][y*W+x]=bad[1][y*W+x]=1;if(!in||m<.5+VR)badV[y*W+x]=1;}
 vector<int>order;for(int i=1;i<=nn;i++)order.push_back(i);
 auto len=[&](int n){double a=1e9,b=-1e9,c=1e9,d=-1e9;for(auto&p:pads)if(p.net==n){a=min(a,p.x0);b=max(b,p.x0);c=min(c,p.y0);d=max(d,p.y0);}return b-a+d-c+(n==1?1e6:0);};
 sort(order.begin(),order.end(),[&](int a,int b){return len(a)<len(b);});
 mt19937 rng(1);int N=W*H;
 for(int it=0;it<400;it++){
  for(int l=0;l<2;l++)T[l].assign(N,0);V.assign(N,0);for(auto&p:pads)stamp(p);
  struct Out{int net,l,x0,y0,x1,y1;};vector<Out>out;int failed=0;double tot=0;int vias=0;
  for(int n:order){vector<int>pi;for(int i=0;i<np;i++)if(pads[i].net==n)pi.push_back(i);if(pi.size()<2)continue;
   vector<char>tree(2*N,0),conn(np,0);
   auto cells=[&](int i){vector<int>c;auto&p=pads[i];for(int k=0;k<2;k++){double px=k?p.x1:p.x0,py=k?p.y1:p.y0;int x=lround((px-ox)/G),y=lround((py-oy)/G);c.push_back(y*W+x);}return c;};
   for(int c:cells(pi[0]))tree[c]=tree[N+c]=1;conn[pi[0]]=1;size_t left=pi.size()-1;vector<Obj>mine;
   while(left){vector<float>D(2*N,1e18f);vector<int>P(2*N,-1);typedef pair<float,int>q;priority_queue<q,vector<q>,greater<q>>Q;
    vector<int>goal(N,-1);for(int i:pi)if(!conn[i])for(int c:cells(i))goal[c]=i;
    for(int i=0;i<2*N;i++)if(tree[i]){D[i]=0;Q.push({0,i});}
    int hit=-1;while(!Q.empty()){auto[d,u]=Q.top();Q.pop();if(d>D[u])continue;int l=u/N,c=u%N,x=c%W,y=c/W;if(goal[c]>=0){hit=u;break;}
     for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++)if(dx||dy){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=W||Y>=H)continue;int k=Y*W+X;if(bad[l][k]||(T[l][k]&&T[l][k]!=n))continue;
       float w=(dx&&dy)?1.414f:1.f;if(l==0&&dx&&!dy)w*=1.35f;if(l==1&&dy&&!dx)w*=1.35f;
       if(P[u]>=0&&P[u]/N==l){int pc=P[u]%N;if(x-pc%W!=dx||y-pc/W!=dy)w+=.4f;}
       if(d+w<D[l*N+k]){D[l*N+k]=d+w;P[l*N+k]=u;Q.push({d+w,l*N+k});}}
     int o=(1-l)*N+c;if(!bad[1-l][c]&&!badV[c]&&(V[c]==0||V[c]==n)&&(T[1-l][c]==0||T[1-l][c]==n)&&d+14<D[o]){D[o]=d+14;P[o]=u;Q.push({d+14,o});}}
    if(hit<0){failed=n;break;}
    int gi=goal[hit%N];conn[gi]=1;left--;for(int c:cells(gi))tree[c]=tree[N+c]=1;
    int u=hit;tot+=D[hit];while(P[u]>=0){int v=P[u];int a=u%N,b=v%N;if(u/N!=v/N){out.push_back({n,2,a%W,a/W,a%W,a/W});vias++;}else out.push_back({n,u/N,b%W,b/W,a%W,a/W});tree[u]=tree[v]=1;u=v;}tree[u]=1;
   }
   if(failed)break;
   for(auto&o:out)if(o.net==n)stamp({n,o.l,ox+o.x0*G,oy+o.y0*G,ox+o.x1*G,oy+o.y1*G,o.l==2?VR:HT});
  }
  if(!failed){fprintf(stderr,"routed, try %d, vias %d\n",it,vias);for(auto&o:out)printf("%d %d %.3f %.3f %.3f %.3f\n",o.net,o.l,ox+o.x0*G,oy+o.y0*G,ox+o.x1*G,oy+o.y1*G);return 0;}
  fprintf(stderr,"%d ",failed);auto p=find(order.begin(),order.end(),failed);int pos=p-order.begin();order.erase(p);order.insert(order.begin()+(pos?rng()%pos/2:0),failed);if(pos==0)shuffle(order.begin(),order.end(),rng);
 }
 fprintf(stderr,"gave up\n");return 1;}
