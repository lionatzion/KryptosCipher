// Independent necessary-condition certificate. Compile with C++17.
// Build the adjusted key directly as six coefficients (five seeds and a bias).
// Incremental row-space membership against each target, no difference stream.
#include <array>
#include <iostream>
#include <string>
#include <cassert>
#include <fstream>
#include <iterator>
using namespace std;
using Expression = array<int,12>;
int main(){
    string text;
    cin>>text;
    if(text.size()!=97)return 2;
    const string known="EASTNORTHEASTBERLINCLOCK";
    int index[24];
    for(int i=0;i<24;i++)index[i]= i<13 ? i+21 : i+50;
    int cnt[6]={};
    long long tests=0;
    const string az="ABCDEFGHIJKLMNOPQRSTUVWXYZ", ka="KRYPTOSABCDEFGHIJLMNQUVWXZ";
    for(int seed=0;seed<371293;seed++){
        int a[5];int q=seed;
        for(int j=0;j<5;j++){a[j]=q%13;q/=13;}
        array<int,6> val[74]={};
        for(int j=0;j<5;j++)val[j][j]=1;
        for(int i=5;i<=73;i++){
            val[i][5]=1;
            for(int j=0;j<5;j++)for(int h=0;h<6;h++)
                val[i][h]=(val[i][h]+a[j]*val[i-5+j][h])%13;
        }
        Expression basis[6]={};
        bool failed[6]={};
        // Compare to the next matching position, scanning from the end.
        for(int j=23;j>=0;--j){
            auto z=known.find(known[j],j+1);
            if(z==string::npos)continue;
            Expression row{};
            int u=index[j],v=index[z];
            for(int h=0;h<6;h++)row[h]=(13+val[u][h]-val[v][h])%13;
            int col=6;
            for(auto alphabet:{&az,&ka})for(int b:{0,1,-1}){
                int d=int(alphabet->find(text[u]))-int(alphabet->find(text[v]));
                row[col++]=(39+d-b*(u%2-v%2))%13;
            }
            bool independent=false;
            for(int h=5;h>=0;--h){
                if(!row[h])continue;
                if(!basis[h][h]){basis[h]=row;independent=true;break;}
                int l=basis[h][h], m=row[h];
                for(int k=0;k<12;k++)row[k]=(l*row[k]-m*basis[h][k]+156)%13;
            }
            if(!independent)
                for(int z=0;z<6;z++)if(row[z+6])failed[z]=true;
        }
        tests++;
        for(int t=0;t<6;t++)if(!failed[t])cnt[t]++;
    }
    cout<<"{\"coefficient_vectors\":"<<tests<<",\"solvable_systems\":[";
    for(int t=0;t<6;t++)cout<<(t?",":"")<<cnt[t];
    cout<<"]}\n";
}
