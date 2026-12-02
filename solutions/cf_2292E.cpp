// CF 2292E "Blush" - verified solution.
// Idea: binary search on the number of rounds r Sunny survives (monotone: surviving r rounds
// implies surviving fewer). With k compliments there are m = min(k+1, r) segments; spreading
// the r rounds as evenly as possible (q or q+1 per segment) is optimal because Aubrey's
// speed doubles inside a segment (exponential), so one long segment is far worse than
// several short ones.
// Why 50: Sunny's position is at most about 1e9 + 1e4 * 30 * (1e8+1) ~ 3e13 < 2^45.
// A segment of length >= 50 makes Aubrey travel ~2^50 ~ 1e15, which always passes Sunny,
// so such r is infeasible. This also keeps 1LL << q free of overflow.
// Why only j = 1 and j = n1 (and n2) are checked: the gap (Sunny - Aubrey) at the end of the
// j-th segment is linear in j, so its minimum is at an endpoint.
#include<bits/stdc++.h>
using namespace std;
typedef long long ll;

ll a, x, k;

bool ok(ll r){
    ll m = min(k + 1, r);
    ll q = r / m, rem = r % m;
    if(q + 1 >= 50 && rem) return false;
    if(q >= 50) return false;
    ll n1 = m - rem, n2 = rem;
    ll c1 = (1LL << q) - 1;
    auto good = [&](ll i, ll A){ return a + i * x > A; };
    for(ll j : {1LL, n1}){
        if(j >= 1 && !good(j * q, j * c1)) return false;
    }
    if(n2 > 0){
        ll c2 = (1LL << (q + 1)) - 1;
        for(ll j : {1LL, n2}){
            if(!good(n1 * q + j * (q + 1), n1 * c1 + j * c2)) return false;
        }
    }
    return true;
}

int main(){
    int t;
    scanf("%d", &t);
    while(t--){
        scanf("%lld %lld %lld", &a, &x, &k);
        ll lo = 1, hi = 30 * (k + 1) + 1;   // lo feasible, hi infeasible
        while(hi - lo > 1){
            ll mid = (lo + hi) / 2;
            if(ok(mid)) lo = mid; else hi = mid;
        }
        printf("%lld\n", a + lo * x);
    }
}
