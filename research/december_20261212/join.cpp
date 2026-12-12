// C++17. For anchor pairs sharing a plaintext letter, subtract their equations.
// Pack the 11 ordered differences (mod 26) in 55 bits without hashing loss.
#include <array>
#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
#include <unordered_map>
#include <cstdint>
#include <stdexcept>
using namespace std;
using Row = array<int,24>;
using Alpha = array<int,26>;
using Token = uint64_t;
struct Key { int primer, sign; };
constexpr int N=100000;
static int digits[74][N];  // consecutive primers form independent vector lanes
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    Row index{};
    for (auto &i:index) if (!(cin>>i) || i<0 || i>=74) return 2;
    for(int v=0;v<N;++v){
        int t=v;
        for(int j=4;j>=0;--j){ digits[j][v]=t%10; t/=10; }
    }
    for(int i=5;i<74;i++)
        for(int v=0;v<N;++v) digits[i][v]=(digits[i-4][v]+digits[i-5][v])%10;
    string id,plain,cipher;
    int n; cin>>n;
    vector<Alpha> family(n);
    for(auto &a:family){
        string s; cin>>s;
        if(s.size()!=26) return 3;
        for(int i=0;i<26;++i) a[s[i]-'A']=i;
    }
    vector<pair<int,int>> reference;
    unordered_map<Token,vector<Key>> keys;
    while(cin>>id>>plain>>cipher){
        if(plain.size()!=24 || cipher.size()!=97) return 4;
        array<vector<int>,26> occ;
        vector<pair<int,int>> pairs;
        Row c{};
        for(int j=0;j<24;++j){
            auto &group=occ[plain[j]-'A'];
            if(!group.empty()) pairs.emplace_back(group.front(),j);
            group.push_back(j); c[j]=cipher[index[j]]-'A';
        }
        if(pairs.size()!=11) return 5;
        if(reference.empty()){
            reference=pairs;
            for(int v=0;v<N;++v) for(int sign:{1,-1}){
                Token h=0;
                for(auto [a,b]:pairs) h=(h<<5) | ((26+sign*(digits[index[b]][v]-digits[index[a]][v]))%26);
                keys[h].push_back({v,sign});
            }
        }
        if(reference!=pairs) return 6;
        vector<vector<int>> repeated;
        for(auto &g:occ) if(g.size()>1) repeated.push_back(g);
        int arc=0, matched=0, passed=0;
        for(int w=0;w<n;++w){
            const auto &alpha=family[w];
            bool viable=true;
            for(const auto &g:repeated){
                // A shortest containing arc can start on a member of the group.
                bool covered=false;
                for(int u:g){
                    bool valid=true;
                    for(int t:g) if((26+alpha[c[t]]-alpha[c[u]])%26>9){ valid=false; break; }
                    if(valid){covered=true;break;}
                }
                if(!covered){viable=false;break;}
            }
            if(!viable) continue;
            ++arc;
            Token h=0;
            for(auto [a,b]:pairs) h=(h<<5) | ((26+alpha[c[b]]-alpha[c[a]])%26);
            auto it=keys.find(h);
            if(it==keys.end()) continue;
            for(auto [v,s]:it->second){
                ++matched;
                int used=0;
                bool ok=true;
                for(const auto &g:occ) if(!g.empty()){
                    int j=g.front(), m=(26+alpha[c[j]]-s*digits[index[j]][v])%26;
                    if(used & (1<<m)){ok=false;break;}
                    used|=1<<m;
                }
                if(ok){++passed; cout<<"hit "<<id<<' '<<w<<' '<<v<<' '<<s<<'\n';}
            }
        }
        cout<<"done "<<id<<' '<<arc<<' '<<matched<<' '<<passed<<'\n'<<flush;
    }
}
