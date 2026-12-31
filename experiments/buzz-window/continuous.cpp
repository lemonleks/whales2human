// Real buffers between millisecond endpoints, with refitting.
// A sensitivity bound with numeric input checks, not directed-rounding interval arithmetic.
#include "engine.hpp"
namespace {
#include "choose.hpp"
constexpr double tau=1e-8;
struct Stationary{
    Vec mu{},sd{},w{},v{};
    vector<Vec> x;
    vector<Vec> testing;
    double variation(const vector<Target>& train,const vector<Target>& test,
                     double radius,bool iscue){
        const int n=int(train.size());
        vector<int> response(n);
        for(int i=0;i<n;i++)response[i]=iscue?train[i].x:train[i].y;
        auto& b=iscue?v:w;
        fit(x,response,b);
        double pos=0,neg=0;
        Vec grad{};
        double slopeAge=0,slopeLen=0;
        for(int i=0;i<n;i++){
            auto& a=x[i];
            double eta=dot(a,b),res=sig(eta)-response[i];
            pos+=sig(eta+tau)-response[i];neg+=sig(eta-tau)-response[i];
            for(int j=1;j<K;j++)grad[j]+=res*a[j];
            if(train[i].a[25]>0)slopeAge-=res;
            slopeLen+=res*train[i].duration_slope;
        }
        check(pos>1e-9 && neg< -1e-9);
        double e=0;
        for(int j=1;j<K;j++)e=hypot(e,grad[j]+10*b[j]);
        check(e<1e-8);
        // Gradient at the nearby exact-intercept solution, and change of predictor columns.
        double resbound=e+sqrt(K-1.)*n*tau/4+1e-9;
        double drift=0,direct=0;
        for(int j:{26,27}){
            double slope=j==26?slopeAge:slopeLen;
            check(sd[j]-radius>1e-5);
            double r=radius/(sd[j]-radius);
            drift=hypot(drift,r*(abs(slope)+abs(grad[j])+n*tau/2+1e-8));
            direct+=2*sqrt(double(n))*r*abs(b[j]);
        }
        double betaBound=(resbound+drift)/10+direct/(4*sqrt(10.));
        auto point=[&](const Vec& u){
            double len=sqrt(max(0.,dot(u,u)-1)),q=0;
            for(int j:{26,27}){
                double r=(2+abs(u[j]))*radius/(sd[j]-radius);
                len+=r;q+=r*abs(b[j]);
            }
            return len*betaBound+q+1e-11;
        };
        double largest=0;
        for(auto& u:x)largest=max(largest,point(u));
        int cnt[3]={};
        for(auto& r:test)cnt[r.group]++;
        double avg=0;
        for(size_t i=0;i<testing.size();i++)avg+=point(testing[i])/(3*cnt[test[i].group]);
        return largest+avg+tau;
    }
    bool estimate(vector<Target> train,vector<Target> test,double middle,double radius,
                  int d,int depth){
        vector<Target> scoring=test;
        auto place=[&](Vec u,const Target& r){
            u[26]-=r.a[25]>0?middle:0;
            u[27]+=middle*r.duration_slope;
            return u;
        };
        mu={};sd={};x.clear();testing.clear();
        for(auto& r:train){
            x.push_back(place(r.a,r));
            for(int j=1;j<K;j++)mu[j]+=x.back()[j];
        }
        for(int j=1;j<K;j++)mu[j]/=x.size();
        for(auto& a:x)for(int j=1;j<K;j++)sd[j]+=(a[j]-mu[j])*(a[j]-mu[j]);
        for(int j=1;j<K;j++){
            sd[j]=sqrt(sd[j]/x.size());
            if(sd[j]<1e-10){check(j<26);sd[j]=1;}
        }
        auto normrow=[&](Vec& a){
            for(int j=1;j<K;j++)a[j]=(a[j]-mu[j])/sd[j];
        };
        for(auto& a:x)normrow(a);
        for(auto& r:test){testing.push_back(place(r.a,r));normrow(testing.back());}
        double dz=variation(train,test,radius,false);
        double dh=variation(train,test,radius,true);
        for(size_t j=0;j<scoring.size();j++){
            auto& t=scoring[j];
            t.eta=dot(w,testing[j]);t.shift=t.x-sig(dot(v,testing[j]));
            t.base=loss(t.y,t.eta);
        }
        Data ds(scoring,3);
        auto best=ds.optimum(-1);
        double at1=0;
        for(auto& t:scoring){
            at1+=t.shift*(t.y-sig(t.eta+t.shift))/(3*ds.fold[t.group].n);
        }
        double upperDerivative=at1+dz/4+5*dh/16+1e-8;
        check(ds.C>dz+1e-8);
        double ub=100*(ds.C*best.first/100+(dz+dh)/4+1e-8)/(ds.C-dz-1e-8);
        if(upperDerivative<0 && ub<.999){
            cout<<d<<','<<middle<<','<<radius<<','<<depth<<','<<ds.n<<','<<best.first<<','
                <<ub<<','<<upperDerivative<<','<<dz<<','<<dh<<'\n';
            return true;
        }
        if(depth>=9 || radius==0){
            cerr<<"unresolved "<<d<<' '<<best.first<<' '<<upperDerivative<<' '<<ub<<'\n';
            return false;
        }
        return estimate(train,test,middle-radius/2,radius/2,d,depth+1)
            && estimate(train,test,middle+radius/2,radius/2,d,depth+1);
    }
};
bool trim(vector<Target>& v){
    auto n=v.size();
    v.erase(remove_if(v.begin(),v.end(),[](const Target& t){return !t.interior;}),v.end());
    return v.size()!=n;
}
}
int main(int argc,char** argv){
    if(argc!=5)return 2;
    int start=stoi(argv[1]),stop=stoi(argv[2]);
    check(30000<=start && start<stop && stop<=90000);
    ifstream f(argv[3]),g(argv[4]);
    auto early=read(f,true),late=read(g,true);
    check(late.size()==964);
    vector<Target>a,b;
    Stationary state;
    cout<<setprecision(16)<<"d,center,radius,depth,n,point,upper,derivative,dz,dh\n";
    for(int d=start;d<stop;d++){
        make_panel(early,d,a);make_panel(late,d,b);
        auto edgeA=a,edgeB=b;
        bool left=trim(a),right=trim(b);
        if(left || right){
            choose(edgeA);
            check(state.estimate(edgeB,edgeA,0,0,d,0));
        }
        choose(a);
        check(state.estimate(b,a,.0005,.0005,d,0));
    }
    cerr<<"converged; max gradient component "<<maxgrad<<"\n";
}
