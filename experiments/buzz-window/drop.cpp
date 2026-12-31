// Omit B outcomes from training and testing, not from either tag's source history.
#include "engine.hpp"
int main(int argc,char** argv){
    if(argc!=5)return 2;
    int start=stoi(argv[1]),stop=stoi(argv[2]);
    check(30000<=start && start<stop && stop<=90000);
    const auto data=read(cin,true);
    array<Fit,N> fits{};
    int a=stoi(argv[3]),b=stoi(argv[4]);
    vector<Target> rows;
    cout<<setprecision(16)<<"d,n,y,pct,oracle,slope\n";
    for(int d=start;d<stop;d++){
        make_panel(data,d,rows);
        rows.erase(remove_if(rows.begin(),rows.end(),[&](const Target& r){
            return r.code==a || r.code==b;
        }),rows.end());
        for(int k=0;k<N;k++)fits[k].assign(rows,k);
        Data z(rows);
        auto best=z.optimum(-1);
        cout<<d<<','<<z.n<<','<<z.positive<<','<<100*z.G/z.C<<','<<best.first<<','<<best.second<<"\n";
    }
    cerr<<"converged; max gradient component "<<maxgrad<<"\n";
}
