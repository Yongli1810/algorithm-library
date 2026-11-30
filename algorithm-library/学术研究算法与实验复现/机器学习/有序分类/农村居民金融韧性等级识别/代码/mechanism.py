"""Deterministic mechanisms from the supplied article, equations 2, 6, 7, 8.

This is an auditable teaching implementation, not a trained prediction model.
No respondent data or fitted CatBoost models were supplied.
"""
from math import isfinite

def funding_state(a, c):
    if a in range(1,7) and c in range(1,4): return 0
    if a in (7,8,9) and c is None: return a-6
    if a in range(1,7) and c in (4,5): return c
    if a is None and c is None: return 6
    if a in range(1,7) and c is None: return 7
    return 8

def funding_features(a,c):
    # Fixed codebook columns: source 1..9,M; difficulty 1..5,M; status 0..8.
    source=list(range(1,10))+[None]
    difficulty=list(range(1,6))+[None]
    if a not in source or c not in difficulty:
        raise ValueError('Out-of-range response needs verification before encoding')
    return [int(a==v) for v in source]+[int(c==v) for v in difficulty]+[int(funding_state(a,c)==v) for v in range(9)]

def threshold_targets(y):
    if y not in (1,2,3,4): raise ValueError('Target must be one of 1,2,3,4')
    return [int(y>k) for k in (1,2,3)]

def project(q):
    """Equal-observation-weight L2 projection; PAVA keeps block sizes."""
    if len(q)!=3 or any(not isfinite(x) or not 0<=x<=1 for x in q):
        raise ValueError('Three finite probabilities in [0,1] required')
    blocks=[]
    for value in q:
        blocks.append([float(value),1])
        while len(blocks)>1 and blocks[-2][0]/blocks[-2][1] < blocks[-1][0]/blocks[-1][1]:
            s2,n2=blocks.pop();s1,n1=blocks.pop()
            blocks.append([s1+s2,n1+n2])
    return [s/n for s,n in blocks for _ in range(n)]

def class_probabilities(q):
    a,b,c=project(q)
    return [1-a,a-b,b-c,c]

def posterior_median(p):
    if len(p)!=4 or any(not isfinite(x) or x<0 for x in p) or abs(sum(p)-1)>1e-10:
        raise ValueError('Four nonnegative probabilities summing to one required')
    total=0
    for j,v in enumerate(p,1):
        total+=v
        if total>=.5: return j
    return 4

def self_check():
    import random
    # Every source/difficulty combination maps to exactly one of nine states.
    counts=[0]*9
    for a in [None,*range(1,10)]:
        for c in [None,*range(1,6)]:
            counts[funding_state(a,c)]+=1
            assert sum(funding_features(a,c))==3
    assert sum(counts)==60 and all(counts)
    expected=[((1,1),0),((7,None),1),((8,None),2),((9,None),3),((1,4),4),((1,5),5),((None,None),6),((1,None),7),((7,1),8)]
    for (a,c),s in expected: assert funding_state(a,c)==s
    assert threshold_targets(3)==[1,1,0]
    assert project([.8,.45,.55])==[.8,.5,.5]
    assert all(abs(x-1.6/3)<1e-12 for x in project([.2,.8,.6]))
    assert posterior_median(class_probabilities([.8,.45,.55]))==2
    assert posterior_median([.5,0,0,.5])==1
    rng=random.Random(2026)
    for _ in range(1000):
        q=[rng.random() for _ in range(3)];v=project(q)
        # Independent exhaustive check of the four possible contiguous partitions.
        a,b,c=q
        candidates=[q,[(a+b)/2]*2+[c],[a]+[(b+c)/2]*2,[sum(q)/3]*3]
        feasible=[w for w in candidates if w[0]>=w[1]>=w[2]]
        optimum=min(sum((x-y)**2 for x,y in zip(w,q)) for w in feasible)
        assert abs(sum((x-y)**2 for x,y in zip(v,q))-optimum)<1e-12
        assert project(v)==v and 1>=v[0]>=v[1]>=v[2]>=0
        p=class_probabilities(q)
        assert min(p)>=0 and abs(sum(p)-1)<1e-12
        decision=posterior_median(p)
        risks=[sum(abs(j-r)*pr for r,pr in enumerate(p,1)) for j in range(1,5)]
        assert risks[decision-1]<=min(risks)+1e-12
    return {'status_combinations':60,'random_projection_and_decision_cases':1000,'result':'PASS'}

if __name__=='__main__':
    print(self_check())
