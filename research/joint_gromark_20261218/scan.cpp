// Exact seed scan using graph potentials and disjoint component translations.
// Input: case count, seed count, node budget; seeds; then id cipher anchor_count
// and zero based (position, plaintext index) pairs. Output one status per seed:
// C cycle, I internal collision, P no packing, U budget exhausted, Y compatible.
#include <algorithm>
#include <array>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <string>
#include <utility>
#include <vector>
using namespace std;
struct Edge { int to, position, direction; };
struct Part { vector<int> vertices; };
struct Choice { uint32_t p=0, c=0; };
int mod(int value) { return (value % 26 + 26) % 26; }

int main() {
    ios::sync_with_stdio(false);
    int cases, count; long long budget;
    if (!(cin >> cases >> count >> budget) || cases < 1 || count < 1 || budget < 0) return 2;
    vector<int> seeds(count);
    for (int &seed : seeds) if (!(cin >> seed) || seed < 0 || seed >= 100000) return 2;
    for (int batch=0; batch<cases; ++batch) {
        string id, cipher; int n;
        if (!(cin >> id >> cipher >> n) || cipher.empty() || n < 0) return 2;
        if (any_of(cipher.begin(), cipher.end(), [](char c){ return c<'A' || c>'Z'; })) return 2;
        array<vector<Edge>,52> graph;
        for (int j=0; j<n; ++j) {
            int i,p;
            if (!(cin >> i >> p) || i<0 || i>=int(cipher.size()) || p<0 || p>=26) return 2;
            int c=cipher[i]-'A'+26;
            graph[p].push_back({c,i,1}); graph[c].push_back({p,i,-1});
        }
        // Freeze connected-component membership; potentials depend on the seed.
        array<bool,52> seen{};
        vector<Part> parts;
        for (int root=0;root<52;++root) if (!seen[root] && !graph[root].empty()) {
            Part part; part.vertices.push_back(root); seen[root]=true;
            for (size_t j=0;j<part.vertices.size();++j)
                for (auto e:graph[part.vertices[j]]) if (!seen[e.to]) {
                    seen[e.to]=true; part.vertices.push_back(e.to);
                }
            parts.push_back(part);
        }
        stable_sort(parts.begin(),parts.end(),[](const Part&a,const Part&b){return a.vertices.size()>b.vertices.size();});
        string statuses; statuses.reserve(count);
        for (int seed:seeds) {
            vector<int> key(max(size_t(5),cipher.size()));
            int value=seed;
            for (int j=4;j>=0;--j) { key[j]=value%10; value/=10; }
            for (size_t j=5;j<cipher.size();++j) key[j]=(key[j-5]+key[j-4])%10;
            array<int,52> pos; pos.fill(-1);
            bool cycle=false, collision=false;
            for (auto &part:parts) {
                pos[part.vertices[0]]=0;
                for (int from:part.vertices) for (auto e:graph[from]) {
                    int target=mod(pos[from]+e.direction*key[e.position]);
                    if (pos[e.to]<0) pos[e.to]=target;
                    else if (pos[e.to]!=target) cycle=true;
                }
                if (cycle) break;
            }
            if (cycle) { statuses+='C'; continue; }
            for (auto &part:parts) {
                uint32_t p=0,c=0;
                for (int x:part.vertices) {
                    uint32_t bit=uint32_t(1)<<pos[x];
                    uint32_t &mask=(x<26?p:c);
                    if (mask&bit) collision=true;
                    mask|=bit;
                }
            }
            if (collision) { statuses+='I'; continue; }
            vector<vector<Choice>> options(parts.size());
            for (size_t j=0;j<parts.size();++j) for (int offset=0;offset<(j?26:1);++offset) {
                Choice choice;
                for (int x:parts[j].vertices) {
                    uint32_t bit=uint32_t(1)<<((pos[x]+offset)%26);
                    (x<26?choice.p:choice.c)|=bit;
                }
                options[j].push_back(choice);
            }
            long long nodes=0; bool exhausted=false;
            // A fixed component order differs from the reference's dynamic MRV.
            function<bool(size_t,uint32_t,uint32_t)> pack = [&](size_t j,uint32_t p,uint32_t c) {
                if (j==options.size()) return true;
                if (nodes>=budget) { exhausted=true; return false; }
                ++nodes;
                for (const auto &choice:options[j]) {
                    if ((p&choice.p) || (c&choice.c)) continue;
                    if (pack(j+1,p|choice.p,c|choice.c)) return true;
                    if (exhausted) return false;
                }
                return false;
            };
            bool good=pack(0,0,0);
            statuses+=good?'Y':(exhausted?'U':'P');
        }
        cout<<id<<' '<<statuses<<'\n'<<flush;
    }
    string extra;
    if (cin >> extra) return 2;
    return 0;
}
