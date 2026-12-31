#include "engine.hpp"
int main(int argc,char** argv){
    if(argc!=3) return 2;
    const int start=stoi(argv[1]),stop=stoi(argv[2]);
    check(30000<=start && start<stop && stop<=90000);
    const auto data=read();
    vector<Target> rows;
    array<Fit,N> fits{};
    cout<<setprecision(16)<<"d,n,y,C,G,pct,brier,poolB,maxpct,w,drop241,drop245,drop255,drop259";
    for(int k=0;k<N;k++) cout<<",n"<<k<<",y"<<k<<",r"<<k<<",c"<<k<<",g"<<k;
    cout<<"\n";
    for(int d=start;d<stop;d++){
        make_panel(data,d,rows);
        for(int k=0;k<N;k++)fits[k].assign(rows,k);
        Data z(rows);
        auto optimum=z.optimum(-1);
        cout<<d<<','<<z.n<<','<<z.positive<<','<<z.C<<','<<z.G<<','<<100*z.G/z.C<<','
            <<z.B<<','<<z.pool/z.n<<','<<optimum.first<<','<<optimum.second;
        for(int k=0;k<N;k++)cout<<','<<z.optimum(k).first;
        for(auto f:z.fold)cout<<','<<f.n<<','<<f.positive<<','<<f.repeat<<','<<f.c/f.n<<','<<f.g/f.n;
        cout<<"\n";
    }
    cerr<<"converged; max gradient component "<<maxgrad<<"\n";
}
