// Reverse and forward transfer. The first fit uses late training, second uses early training.
#include "engine.hpp"
namespace {
struct Prediction {
    double pct, slope;
};
Prediction rate(const Data& ds,double w,int count){
    double g=0,d=0,c=0;
    for(auto& r:ds.rows)if(r.group<count){
        double z=r.eta+w*r.shift,a=1./ds.fold[r.group].n;
        g+=a*(r.base-loss(r.y,z)); c+=a*r.base; d+=a*r.shift*(r.y-sig(z));
    }
    return {g*100/c,d*100/c};
}
pair<double,double> joint(const vector<const Data*>& panels, double high){
    if(high==0)return {0,0};
    double low=0;
    for(int iter=0;iter<52;iter++){
        double x=.5*(low+high);
        Prediction minval={1e9,0};
        for(auto ds:panels){
            auto z=rate(*ds,x,ds->groups);
            if(z.pct<minval.pct)minval=z;
        }
        if(abs(minval.slope)*(high-low)<1e-10)return {minval.pct,x};
        if(minval.slope>0)low=x;else high=x;
    }
    throw runtime_error("shared slope did not converge");
}
void predict(Fit& fit, const vector<Target>& train,vector<Target>& test){
    vector<Target> all=train;
    all.insert(all.end(),test.begin(),test.end());
    for(size_t k=train.size();k<all.size();k++)all[k].group=99;
    fit.assign(all,99);
    for(size_t k=0;k<test.size();k++){
        int g=test[k].group;
        test[k]=all[k+train.size()];
        test[k].group=g;
    }
}
#include "choose.hpp"
}
int main(int argc,char** argv){
    const bool blind=argc==6 && string(argv[5])=="--no-lag";
    if(argc!=5 && !blind)return 2;
    int start=stoi(argv[1]),stop=stoi(argv[2]);
    check(30000<=start && start<stop && stop<=90000);
    ifstream f(argv[3]),g(argv[4]);
    auto early=read(f,true),late=read(g,true);
    check(late.size()==964);
    Fit trainEarly,trainLate;
    array<Fit,N> folds{};
    vector<Target> a,b;
    cout<<setprecision(16)<<"d,early_n,early_y,early_pct,early_oracle,early_w,late_n,late_y,late_pct,late_oracle,late_w";
    cout<<",cv_pct,cv_oracle,cv_w,shared2,beta2,shared3,beta3,only2017,earlyB,lateB";
    for(int j=0;j<7;j++)cout<<",fold"<<j;
    cout<<"\n";
    for(int d=start;d<stop;d++){
        make_panel(early,d,a);
        make_panel(late,d,b);
        choose(a);
        if(blind){
            for(auto& r:a)r.a[20]=0;
            for(auto& r:b)r.a[20]=0;
        }
        auto cv=b;
        predict(trainEarly,a,b);
        predict(trainLate,b,a); // Uses only a's target and b's design and labels, never the assigned logits.
        Data testEarly(a,3),testLate(b);
        for(int k=0;k<N;k++)folds[k].assign(cv,k);
        Data validation(cv);
        auto [e,ew]=testEarly.optimum(-1);
        auto [l,lw]=testLate.optimum(-1);
        auto [v,vw]=validation.optimum(-1);
        double toph=max(ew,lw);
        auto best2=joint({&testEarly,&testLate},min(e,l)>0?toph:0);
        auto best3=joint({&testEarly,&testLate,&validation},min({e,l,v})>0?max(toph,vw):0);
        check(best2.first<=min(e,l)+1e-8 && best3.first<=min(best2.first,v)+1e-8);
        auto first=testEarly.fold[0];
        double control=100*(3*testEarly.G-first.g/first.n)/(3*testEarly.C-first.c/first.n);
        cout<<d;
        for(auto* a0:{&testEarly,&testLate}){
            cout<<','<<a0->n<<','<<a0->positive<<','<<100*a0->G/a0->C;
            if(a0==&testEarly)cout<<','<<e<<','<<ew;
            else cout<<','<<l<<','<<lw;
        }
        cout<<','<<100*validation.G/validation.C<<','<<v<<','<<vw
            <<','<<best2.first<<','<<best2.second<<','<<best3.first<<','<<best3.second
            <<','<<control<<','<<testEarly.B<<','<<testLate.B;
        for(auto* a0:{&testEarly,&testLate})
            for(int j=0;j<a0->groups;j++)cout<<','<<a0->fold[j].g/a0->fold[j].n;
        cout<<"\n";
    }
    cerr<<"converged; max gradient component "<<maxgrad<<"\n";
}
