// Tenth- and millisecond boundary checks without reading future calls.
// Standard C++17. Input is private output of prepare.py. Output is aggregated by encounter.
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>
#include <fstream>
#include <map>
using namespace std;
namespace {
constexpr int K=28, N=4, U=60000;
constexpr double beta=0.40546510810816438198;
using Vec=array<double,K>;
using Mat=array<Vec,K>;
void check(bool ok) { if(!ok) throw runtime_error("condition failed"); }
struct Raw {
    int group, y,lag, earlier,later,code=0;
    Vec context{};
    vector<int> marks, starts;
    vector<pair<int,int>> spans;
};
struct Target {
    int group,y,x;
    Vec a;
    double eta=0, shift=0, base=0;
    int code=0;
    int duration_slope=0;
    bool interior=true;
};
istream* data_in=&cin;
int number(){int n; check(bool(*data_in>>n) && n>=0 && n<1000000); return n;}
vector<int> items(){
    vector<int> v(number());
    for(auto& z:v)z=number();
    return v;
}
vector<Raw> read(istream& input=cin,bool codes=false){
    data_in=&input;
    vector<Raw> a;
    int g;
    while(input>>g){
        Raw r;
        r.group=g; if(codes)r.code=number(); r.y=number();r.lag=number();r.earlier=number();r.later=number();
        check(0<=g && g<N && r.y<=1 && r.lag>=30000 && r.lag<90000);
        r.context[0]=1.;
        for(int j=1;j<=20;j++)check(bool(input>>r.context[j]) && isfinite(r.context[j]));
        r.marks=items();r.starts=items();
        r.spans.resize(number());
        for(auto& s:r.spans){ s.first=number();s.second=number();check(s.first<s.second); }
        a.push_back(r);
    }
    check(input.eof() && (codes || a.size()==964) && !a.empty());
    return a;
}
void make_panel(const vector<Raw>& pool,int d,vector<Target>& rows){
    rows.clear();
    for(auto& r:pool){
        if((d>r.lag && !r.earlier)||(d<r.lag && !r.later))continue;
        // A start with age s belongs to bin j from the right when d+jU < s <= d+(j+1)U.
        int seen[5]={};
        for(int s:r.marks)if(d<s && s<=d+5*U)seen[(s-1-d)/U]=1;
        if(!seen[1] && !seen[2])continue;
        Vec v=r.context;
        for(int j=1;j<=4;j++)v[25-j]=seen[j];
        const int a=d+U,b=d+4*U;
        int n=0,first=b,len=0;
        for(int t:r.starts)if(a<t && t<=b){n++;first=min(first,t);}
        for(auto s:r.spans)len+=max(0,min(s.second,b)-max(s.first,a));
        v[25]=n;v[26]=(first-a)/1000.;v[27]=len/1000.;
        check(v[26]>=0 && v[26]<=180 && v[27]<=180);
        rows.push_back({r.group,r.y,seen[0],v}); rows.back().code=r.code;
        auto& last=rows.back();
        last.interior=(d!=r.lag || r.earlier);
        int next=0;
        for(auto s:r.spans)next+=max(0,min(s.second,b+1)-max(s.first,a+1));
        last.duration_slope=next-len;
        check(abs(last.duration_slope)<=1);
    }
}
double sig(double z){return 1./(1.+exp(-z));}
double loss(int y,double z){return log1p(exp(y ? -z : z));}
double dot(const Vec& a,const Vec& b){
    double v=0;
    for(int j=0;j<K;j++)v+=a[j]*b[j];
    return v;
}
Vec solve(Mat& m,Vec rhs){
    // Cholesky, lower triangle supplied.
    for(int i=0;i<K;i++){
        for(int j=0;j<=i;j++){
            double s=m[i][j];
            for(int k=0;k<j;k++)s-=m[i][k]*m[j][k];
            if(j==i){check(s>0);m[i][j]=sqrt(s);}
            else m[i][j]=s/m[j][j];
        }
        for(int j=0;j<i;j++)rhs[i]-=m[i][j]*rhs[j];
        rhs[i]/=m[i][i];
    }
    for(int i=K-1;i>=0;i--){
        for(int j=i+1;j<K;j++)rhs[i]-=m[j][i]*rhs[j];
        rhs[i]/=m[i][i];
    }
    return rhs;
}
double maxgrad=0;
void fit(const vector<Vec>& x,const vector<int>& y,Vec& w){
    // Previous solution for this fold only initializes Newton. Check gradient on current fit.
    for(int it=0;it<50;it++){
        Mat m{};Vec rhs{};
        for(int j=1;j<K;j++){rhs[j]=-10*w[j];m[j][j]=10;}
        for(size_t i=0;i<x.size();i++){
            const Vec& a=x[i];
            double p=sig(dot(a,w)), r=y[i]-p, q=p*(1.-p);
            for(int j=0;j<K;j++){
                rhs[j]+=r*a[j];
                double t=q*a[j];
                for(int k=0;k<=j;k++)m[j][k]+=t*a[k];
            }
        }
        double norm=0;
        for(double z:rhs){check(isfinite(z));norm=max(norm,abs(z));}
        if(norm<1e-10){maxgrad=max(norm,maxgrad);return;}
        Vec step=solve(m,rhs);
        for(int j=0;j<K;j++)w[j]+=step[j];
    }
    throw runtime_error("logit fit failed");
}
struct Fit{
    Vec c{}, q{};
    void assign(vector<Target>& rows,int omit){
        Vec mu{},s{};
        vector<Vec> x; vector<int> y,labels;
        for(auto& r:rows)if(r.group!=omit){
            x.push_back(r.a); y.push_back(r.y);labels.push_back(r.x);
            for(int j=1;j<K;j++)mu[j]+=r.a[j];
        }
        check(!x.empty());
        for(int j=1;j<K;j++)mu[j]/=x.size();
        for(auto& v:x)for(int j=1;j<K;j++){
            double u=v[j]-mu[j];s[j]+=u*u;
        }
        s[0]=1;
        for(int j=1;j<K;j++){
            s[j]=sqrt(s[j]/x.size());
            s[j]=(s[j]<1e-10?1.:1./s[j]);
        }
        auto standardize=[&](Vec& v){
            for(int j=1;j<K;j++)v[j]=(v[j]-mu[j])*s[j];
        };
        for(auto& v:x)standardize(v);
        fit(x,y,c);fit(x,labels,q);
        for(auto& r:rows)if(r.group==omit){
            Vec v=r.a;standardize(v);
            r.eta=dot(v,c); r.shift=r.x-sig(dot(v,q));r.base=loss(r.y,r.eta);
            check(isfinite(r.base));
        }
    }
};
struct Metrics {
    int n=0, positive=0, repeat=0;
    double c=0,g=0,sl=0,brier=0;
    void add(const Target& r){
        n++;positive+=r.y;repeat+=r.x;c+=r.base;
        const double newlog=r.eta+beta*r.shift;
        g+=r.base-loss(r.y,newlog);
        sl+=r.shift*(r.y-sig(r.eta));
        double a=r.y-sig(r.eta),b=r.y-sig(newlog);
        brier+=a*a-b*b;
    }
};
struct Data {
    const vector<Target>& rows;
    array<Metrics,N> fold{};
    int n=0,positive=0,groups=N;
    double C=0,G=0,B=0,pool=0;
    explicit Data(const vector<Target>& v,int n_groups=N):rows(v),groups(n_groups) {
        for(const auto& r:rows)fold[r.group].add(r);
        for(int j=0;j<groups;j++){
            auto& f=fold[j];
            check(f.positive>0 && f.repeat>0 && f.repeat<f.n && f.positive<f.n);
            n+=f.n;positive+=f.positive;
            C+=f.c/f.n/groups;G+=f.g/f.n/groups;B+=f.brier/f.n/groups;pool+=f.brier;
        }
    }
    pair<double,double> optimum(int omit)const{
        double den=0,s0=0;
        for(int k=0;k<groups;k++)if(k!=omit){
            den+=fold[k].c/fold[k].n;
            s0+=fold[k].sl/fold[k].n;
        }
        if(s0<=0)return {0,0};
        auto deriv=[&](double w){
            double g=0,h=0;
            for(auto& r:rows)if(r.group!=omit){
                double p=sig(r.eta+w*r.shift),a=r.shift/fold[r.group].n;
                g+=a*(r.y-p); h+=a*r.shift*p*(1.-p);
            }
            return pair<double,double>{g,h};
        };
        double l=0,u=1;
        while(deriv(u).first>0){u*=2.;check(u<=1024.);}
        double w=.5*(l+u),x=0;
        for(int j=0;j<70;j++){
            auto [g,h]=deriv(w);
            if(g>0)l=w;else u=w;
            if(abs(g)*(u-l)<1e-13 || u-l<1e-13)break;
            x=w+g/h;
            if(!(l<x && x<u))x=.5*(l+u);
            w=x;
        }
        double g=0;
        for(auto& r:rows)if(r.group!=omit)
            g+=(r.base-loss(r.y,r.eta+w*r.shift))/fold[r.group].n;
        double bound=abs(deriv(w).first)*(u-l);
        check(isfinite(g) && bound<1e-11);
        return {100*g/den,w};
    }
};
}
