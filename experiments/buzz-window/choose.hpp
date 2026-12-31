void choose(vector<Target>& v){
    // The input is ordered by donor name within encounter. Strictly earlier lag wins.
    map<pair<int,int>,size_t> pos;
    size_t j=0;
    for(size_t i=0;i<v.size();i++){
        auto p=make_pair(v[i].group,v[i].code);
        auto location=pos.find(p);
        if(location==pos.end()){
            pos[p]=j;v[j++]=v[i];
        } else {
            Target& old=v[location->second];
            check(old.y==v[i].y);
            if(v[i].a[20]<old.a[20])old=v[i];
        }
    }
    v.resize(j);
}
