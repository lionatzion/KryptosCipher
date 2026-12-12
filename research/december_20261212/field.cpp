// Over F13. Solve repeated-letter equations for all allowed recurrence taps.
// The core tests solvability. No null space is discarded by requiring full rank.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
using V=array<int,5>;
using R=array<int,11>;
using Matrix=array<V,11>;
const int inverse[]={0,1,7,9,10,8,11,2,5,3,4,6,12};
int main(){
    int n;
    cin>>n;
    R start{},finish{};
    for(int i=0;i<11;++i)cin>>start[i]>>finish[i];
    vector<R> rhs(n);
    for(auto &r:rhs) for(int &z:r) cin>>z;
    if(!cin) return 2;
    int ranks[6]={};
    for(int id=0;id<371293;id++){
        V a{};int u=id;
        for(int &z:a){z=u%13;u/=13;}
        V d[73]={},sum[74]={};
        for(int i=0;i<5;i++) d[i][i]=1;
        for(int i=5;i<73;i++) for(int j=0;j<5;j++){
            int v=0;
            for(int h=0;h<5;h++) v+=a[h]*d[i-1-h][j];
            d[i][j]=v%13;
        }
        for(int i=0;i<73;i++)
            for(int j=0;j<5;j++)sum[i+1][j]=(sum[i][j]+d[i][j])%13;
        Matrix m{};
        R e[11]={};
        for(int i=0;i<11;++i){
            for(int j=0;j<5;++j)m[i][j]=(13+sum[finish[i]][j]-sum[start[i]][j])%13;
            e[i][i]=1;
        }
        int r=0;
        for(int j=0;j<5;j++){
            int pivot=r;
            while(pivot<11 && !m[pivot][j])pivot++;
            if(pivot==11)continue;
            swap(m[pivot],m[r]);swap(e[pivot],e[r]);
            for(int i=r+1;i<11;++i){
                int f=(13-m[i][j])*inverse[m[r][j]]%13;
                if(!f)continue;
                for(int h=j;h<5;h++)m[i][h]=(m[i][h]+f*m[r][h])%13;
                for(int h=0;h<11;h++)e[i][h]=(e[i][h]+f*e[r][h])%13;
            }
            r++;
        }
        ranks[r]++;
        for(int t=0;t<n;t++){
            bool ok=true;
            for(int i=r;i<11;i++){
                int w=0;
                for(int j=0;j<11;++j)w+=e[i][j]*rhs[t][j];
                if(w%13){ok=false;break;}
            }
            if(ok) cout<<t<<' '<<id<<' '<<r<<'\n';
        }
    }
    cout<<"ranks";
    for(int x:ranks)cout<<' '<<x;
    cout<<'\n';
}
