# Build {4,3,5} quotient data for the H^3 viewer.
# Generators a,b,c,d: (ab)^4 (bc)^3 (cd)^5; cell=<a,b,c>, face stab=<a,b,d>, edge=<a,c,d>, vertex=<b,c,d>.
import json, numpy as np, sys
phi=(1+5**.5)/2
V=[]
for s1 in (1,-1):
  for s2 in (1,-1):
    V+=[(0,s1,s2*phi),(s1,s2*phi,0),(s2*phi,0,s1)]
V=np.array(V,float)
def refl(n): n=np.array(n,float);n/=np.linalg.norm(n);return np.eye(3)-2*np.outer(n,n)
def perm(R): W=V@R.T;return tuple(int(np.argmin(np.linalg.norm(V-w,axis=1))) for w in W)
P0=V[0];nb=[i for i in range(12) if abs(np.linalg.norm(V[i]-P0)-2)<1e-6]
v1=nb[0];v2=[i for i in nb if abs(np.linalg.norm(V[i]-V[v1])-2)<1e-6][0];P1,P2=V[v1],V[v2]
S=[perm(refl(P1-P0)),perm(refl((P2-P1)-np.dot(P2-P1,P0)/np.dot(P0,P0)*P0)),perm(refl(np.cross(P0,P1)))]
e12=tuple(range(12))
def comp(p,q): return tuple(p[q[i]] for i in range(12))
fi=[4,2,1,31,16,8,31,16,8,4,2,1]   # 5-dim module found by danzer.py
reach={0:0}
for i in range(12):
    for m,c in list(reach.items()): reach.setdefault(m^fi[i],c|(1<<i))
def gm(g,m):
    c=reach[m];r=0
    for i in range(12):
        if c>>i&1: r^=fi[g[i]]
    return r
def mul0(x,y): return (x[0]^gm(x[1],y[0]),comp(x[1],y[1]))
GEN=[(fi[0],e12)]+[(0,s) for s in S]
E=(0,e12)
def closure(gens,mul):
    L=[E];I={E:0}
    for x in L:
        for r in gens:
            y=mul(x,r)
            if y not in I:I[y]=len(L);L.append(y)
    return L,I
L,I=closure(GEN,mul0)
print('|G|',len(L))
def center(L,mul):
    return [z for z in L if all(mul(z,g)==mul(g,z) for g in GEN)]
Z=[z for z in center(L,mul0) if z!=E]
print('center',len(Z))
def make(L,I,mul,canon):
    n=len(L)
    R=[[I[canon(mul(x,g))] for x in L] for g in GEN]
    Lt=[[I[canon(mul(g,x))] for x in L] for g in GEN]
    def sub(ids):
        gens=[GEN[i] for i in ids];H={canon(E)};fr=[canon(E)]
        while fr:
            nf=[]
            for x in fr:
                for g in gens:
                    y=canon(mul(x,g))
                    if y not in H:H.add(y);nf.append(y)
            fr=nf
        return H
    C=sub([0,1,2]);ST=[C,sub([0,1,3]),sub([0,2,3]),sub([1,2,3])]
    K=[C,sub([0,1]),sub([0,2]),sub([1,2])]
    cell=[-1]*n;k=0
    for i,x in enumerate(L):
        if cell[i]<0:
            for c in C: cell[I[canon(mul(x,c))]]=k
            k+=1
    mv=[]
    cnt=[]
    for t in range(4):
        Mset={canon(mul(c,s)) for c in C for s in ST[t]}
        mv.append(''.join('1' if L[i] in Mset else '0' for i in range(n)))
        cnt.append(len(Mset)//len(K[t]))   # stickers of type t in twist region
    print('cells',k,'|C|',len(C),'stabs',[len(s) for s in ST],'region stickers by type',cnt,'sum',sum(cnt),'(233 if region embeds)')
    return dict(n=n,R=R,L=Lt,cell=cell,ncell=k,move=mv,region=cnt)
D={}
D['g3840']=make(L,I,mul0,lambda x:x)
if Z:
    z=Z[0]
    def canon(x):return min(x,mul0(x,z))
    Lq=[];Iq={}
    for x in L:
        c=canon(x)
        if c not in Iq: Iq[c]=len(Lq);Lq.append(c)
    D['g1920']=make(Lq,Iq,mul0,canon)
json.dump(D,open(sys.argv[1],'w'),separators=(',',':'))
