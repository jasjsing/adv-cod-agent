"""Run review mode on a good and a bad solution. Run: python -m tests.review_check"""
from pathlib import Path

from agent import reviewer
from agent.problem import load_problem

URL = "https://codeforces.com/contest/2292/problem/E"
BAD = r"""#include <bits/stdc++.h>
using namespace std;
int main(){int t;cin>>t;while(t--){long long a,x,k;cin>>a>>x>>k;
long long s=a,au=0,v=1,left=k,last=a;
while(true){s+=x; if(au+v>=s){ if(left>0){left--;au+=1;v=2;} else break;}
else { if(left>0&&v>=4){left--;au+=1;v=2;} else {au+=v;v*=2;} }
if(au>=s)break; last=s;}
cout<<last<<"\n";}}
"""


def show(name: str, code: str, p) -> None:
    r = reviewer.review(p, code, on_status=lambda m: None)
    print(f"===== {name} =====")
    print("compiled:", r.compiled, "| samples_ok:", r.samples_ok)
    print("\n".join(r.sample_report))
    print(r.review[:1500], "\n")


def main() -> None:
    p = load_problem(URL)
    good = Path("solutions/cf_2292E.cpp").read_text(encoding="utf-8")
    show("GOOD (user verified)", good, p)
    show("BAD (greedy)", BAD, p)


if __name__ == "__main__":
    main()
