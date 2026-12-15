# Danzer 2^K construction: Gamma({4,3,5} quotient) = M x| [3,5], M = quotient of F2^12 (icosahedron vertices)
import itertools, numpy as np, json
phi=(1+5**.5)/2
V=[]
for s1 in (1,-1):
  for s2 in (1,-1):
    V+= [(0,s1,s2*phi),(s1,s2*phi,0),(s2*phi,0,s1)]
V=np.array(V,float)
def refl(n):
    n=np.array(n,float);n/=np.linalg.norm(n);return np.eye(3)-2*np.outer(n,n)
def perm(R):
    W=V@R.T;return tuple(int(np.argmin(np.linalg.norm(V-w,axis=1))) for w in W)
# base flag: v0, adjacent v1, face v0v1v2
v0=0; d=np.linalg.norm(V-V[0],axis=1); nb=[i for i in range(12) if abs(d[i]-2)<1e-6]
v1=nb[0]; v2=[i for i in nb if abs(np.linalg.norm(V[i]-V[v1])-2)<1e-6][0]
P0,P1,P2=V[v0],V[v1],V[v2]
c_e=(P0+P1)/2; c_f=(P0+P1+P2)/3
s0=refl(P1-P0)                        # swaps v0,v1, fixes edge midpoint & face center
s1=refl(np.cross(P0, c_f) if False else (P2-P1) - np.dot(P2-P1,P0)/np.dot(P0,P0)*P0)  # fixes v0, swaps v1,v2
s2=refl(np.cross(P0,P1))              # fixes v0,v1 (the face plane... no: plane through 0,v0,v1)
S=[perm(R) for R in (s0,s1,s2)]
print('sigma',S)
def comp(p,q): return tuple(p[q[i]] for i in range(12))  # p after q
def order(p):
    e=tuple(range(12));k=1;x=p
    while x!=e: x=comp(p,x);k+=1
    return k
print('orders s0s1,s1s2,s0s2',order(comp(S[0],S[1])),order(comp(S[1],S[2])),order(comp(S[0],S[2])))
# icosahedral group closure
e=tuple(range(12));I={e};fr=[e]
while fr:
    nf=[]
    for x in fr:
        for s in S:
            y=comp(s,x)
            if y not in I:I.add(y);nf.append(y)
    fr=nf
print('|[3,5]|',len(I))
# invariant subspaces of F2^12 of dim 4: cyclic submodules + sums
def span(vecs):
    basis=[]  # int bitmasks, reduced
    for v in vecs:
        for b in basis: v=min(v,v^b)
        if v: basis.append(v)
    return basis
def act(p,v): return sum(1<<p[i] for i in range(12) if v>>i&1)
gens=S
def submod(v):
    B=span([v]);fr=[v]
    allv={0}
    # closure under gens
    vecs=[v];i=0
    while i<len(vecs):
        for g in gens:
            w=act(g,vecs[i])
            nb=span(B+[w])
            if len(nb)>len(B):B=nb;vecs.append(w)
        i+=1
    return B
def canon(B):
    # full set of span as frozenset
    s={0}
    for b in B: s|={x^b for x in s}
    return frozenset(s)
subs={}
for v in range(1,1<<12):
    B=submod(v)
    if len(B)<=6: subs[canon(B)]=len(B)
print('cyclic submodule dims',sorted(subs.values()))
res=[]
for Wset,dm in subs.items():
    if dm not in (5,6): continue
    W=span(sorted(Wset))
    f=[tuple((w>>i)&1 for w in W) for i in range(12)]  # f_v in F2^4
    res.append(f)
# build group for each
def build(f):
    fi=[int(''.join(map(str,x)),2) for x in f]
    print('f_v',fi)
    # action of g on M: f_v -> f_{g v}; as linear map, determine on basis by solving: we just act on m as sum of f_v's
    # represent m as int in F2^4; precompute for each g the map on M using expressing m in terms of f_v's
    # find coefficients expressing each basis element as sum of f_v
    reach={0:0}
    for i in range(12):
        for m,c in list(reach.items()):
            reach.setdefault(m^fi[i],c|(1<<i))
    def gm(g,m):
        c=reach[m];r=0
        for i in range(12):
            if c>>i&1: r^=fi[g[i]]
        return r
    def mul(x,y): return (x[0]^gm(x[1],y[0]), comp(x[1],y[1]))
    R=[(fi[v0],e)]+[(0,s) for s in S]
    E=(0,e);G={E:0};L=[E]
    for x in L:
        for r in R:
            y=mul(r,x)
            if y not in G:G[y]=len(L);L.append(y)
    def ordr(x):
        k=1;y=x
        while y!=E:y=mul(x,y);k+=1
        return k
    def sub(gs):
        H={E};fr=[E]
        while fr:
            nf=[]
            for x in fr:
                for r in gs:
                    y=mul(r,x)
                    if y not in H:H.add(y);nf.append(y)
            fr=nf
        return len(H)
    o=[[ordr(mul(R[i],R[j])) for j in range(4)] for i in range(4)]
    return len(L),o,sub(R[:3]),sub(R[1:]),L,G,R,mul
for f in res:
    n,o,c,vf,L,G,R,mul=build(f)
    print('|G|',n,'orders',o,'cell',c,'vertfig',vf,'cells',n//c)
    if c==48 and vf==120 and n<=3840:
        perms=[[G[mul(L[i],r)] for i in range(n)] for r in R]   # right mult: x -> x r
        json.dump(perms,open('reps435.json','w'));print('saved')
        break
