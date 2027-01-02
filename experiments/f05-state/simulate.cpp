#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>
using namespace std;
double uniform01(mt19937_64& g) { return (g() >> 11) * 0x1p-53; }
struct Row {
    double x[9], y, b, u, v, w;
    int fast;
};
using Study = vector<vector<Row>>;
Study draw(int seed) {
    mt19937_64 g(seed);
    Study days(8);
    int sizes[]={13,5,7,12}, counts[]={1,1,2,5};
    for(int i=0;i<8;i++){
        int n=sizes[i%4];
        double b=.04*(1+int(3*uniform01(g)));
        vector<int> flags(n);
        fill_n(flags.begin(),counts[i%4],1);
        for(int j=n-1;j>0;j--) swap(flags[j],flags[int((j+1)*uniform01(g))]);
        for(int f:flags){
            Row r{};
            r.fast=f; r.b=b;
            for(int j=0;j<7;j++) r.x[j]=uniform01(g);
            r.u=uniform01(g); r.v=uniform01(g); r.w=uniform01(g);
            days[i].push_back(r);
        }
    }
    return days;
}
// Last column is always the cue. Use training moments for ridge in raw units.
double loss(const Study& days,int omit,int p,bool& positive){
    double total=0;
    for(int test=0;test<int(days.size());test++){
        if(test==omit) continue;
        double mu[9]={},a[9][10]={},mean=0;
        int n=0;
        for(int i=0;i<int(days.size());i++) if(i!=test && i!=omit)
            for(auto& r:days[i]){
                n++; mean+=r.y;
                for(int j=0;j<p;j++){
                    mu[j]+=r.x[j];
                    for(int k=j;k<p;k++) a[j][k]+=r.x[j]*r.x[k];
                    a[j][p]+=r.x[j]*r.y;
                }
            }
        mean/=n;
        for(int j=0;j<p;j++) mu[j]/=n;
        for(int j=0;j<p;j++){
            for(int k=j;k<p;k++) a[k][j]=a[j][k]-=n*mu[j]*mu[k];
            a[j][p]-=n*mu[j]*mean;
            a[j][j]*=1+5.0/n;
            if(a[j][j]<=n*1e-24) a[j][j]=1;
        }
        for(int j=0;j<p;j++){
            assert(a[j][j]>0);
            for(int k=j+1;k<p;k++){
                double t=a[k][j]/a[j][j];
                for(int l=j+1;l<=p;l++) a[k][l]-=t*a[j][l];
            }
        }
        double beta[9]={};
        for(int j=p-1;j>=0;j--){
            double t=a[j][p];
            for(int k=j+1;k<p;k++) t-=a[j][k]*beta[k];
            beta[j]=t/a[j][j];
        }
        positive &= beta[p-1]>0;
        double sum=0;
        for(auto& r:days[test]){
            double pred=mean;
            for(int j=0;j<p;j++) pred+=(r.x[j]-mu[j])*beta[j];
            double err=clamp(pred,0.,1.)-r.y;
            sum+=err*err;
        }
        total+=sum/days[test].size();
    }
    assert(isfinite(total));
    return total/(days.size()-(omit>=0));
}
int assess(Study days,double d,int mode,bool shared,bool trace){
    int events=0, p=mode?8:7;
    for(auto& day:days){
        bool any=false;
        for(auto& r:day){
            double prob=r.b+d*r.fast, q=.1+.8*r.fast, hi=r.b+d*.9/.8;
            r.y=r.u<prob;
            any|=bool(r.y);
            if(shared && d>0) q*=r.y?hi/prob:(1-hi)/(1-prob);
            assert(q>=0 && q<=1);
            r.x[7]=(r.v<q) != (mode==1 && r.w<.2);
            r.x[p]=r.fast;
        }
        events+=any;
    }
    if(events<2 && !trace) return 0;
    bool ok=true, ignored=true;
    double base=loss(days,-1,p,ignored),full=loss(days,-1,p+1,ok);
    if(trace){
        printf("fit %.15g %.15g\n",base,full);
        for(int i=0;i<int(days.size());i++) for(auto& r:days[i]){
            printf("%d %.0f",i,r.y);
            for(int j=0;j<=p;j++) printf(" %.17g",r.x[j]);
            puts("");
        }
        return 0;
    }
    if(base-full<.01 || !ok) return 1;
    for(int i=0;i<int(days.size());i++)
        if(loss(days,i,p,ignored)<=loss(days,i,p+1,ignored)) return 2;
    mt19937_64 g(0);
    int hits=0;
    for(int rep=0;rep<999;rep++){
        for(auto& day:days){
            int n=day.size(),shift=int(n*uniform01(g));
            for(int j=0;j<n;j++) day[j].x[p]=day[(j+n-shift)%n].fast;
        }
        if(loss(days,-1,p+1,ignored)<=full+1e-12 && ++hits>=50) return 3;
    }
    return 4;
}
int main(int argc,char**){
    if(argc>1) return assess(draw(5601),.3,1,true,true);
    puts("days,effect,mode,unsupported,direct,shared,direct_only,shared_only");
    for(int n:{3,4,8}) for(double d:{0.,.1,.3}) for(int m=0;m<3;m++){
        int unsupported=0,a=0,b=0,c=0,e=0;
        for(int t=0;t<400;t++){
            Study days=draw(5601+t);
            days.resize(n==3?4:n);
            if(n==3) days.erase(days.begin());
            int x=assess(days,d,m,false,false);
            int y=assess(days,d,m,true,false);
            if(!m || !d) assert(x==y);
            assert((x==0)==(y==0));
            unsupported+=x==0; a+=x==4; b+=y==4;
            c+=x==4 && y!=4; e+=y==4 && x!=4;
        }
        printf("%d,%.1f,%d,%d,%d,%d,%d,%d\n",n,d,m,unsupported,a,b,c,e);
        fflush(stdout);
    }
}
