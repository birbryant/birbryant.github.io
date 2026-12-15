import json,sys
from sympy import Matrix
from sympy.matrices.normalforms import smith_normal_form
from sympy.polys.domains import ZZ
G=json.load(open(sys.argv[1]));n=G['n'];R=G['R']
def cosets(ids):
    lab=[-1]*n;k=0
    for s in range(n):
        if lab[s]>=0:continue
        q=[s];lab[s]=k
        for x in q:
            for i in ids:
                y=R[i][x]
                if lab[y]<0:lab[y]=k;q.append(y)
        k+=1
    return lab,k
T,nT=cosets([0,1,2]);F,nF=cosets([0,1,3]);E,nE=cosets([0,2,3]);V,nV=cosets([1,2,3])
print('tets',nT,'faces',nF,'edges',nE,'cusps',nV)
# canonical orientation of each dual edge: from tet of min chamber in face
rep=[None]*nF
for x in range(n):
    if rep[F[x]] is None: rep[F[x]]=x
src=[T[rep[f]] for f in range(nF)];dst=[T[R[3][rep[f]]] for f in range(nF)]
# chambers of face f in src tet: those x in face with T[x]==src (careful if src==dst)
d1=[[0]*nF for _ in range(nT)]
for f in range(nF):
    d1[src[f]][f]-=1;d1[dst[f]][f]+=1
# side of a chamber within its face: same side as rep iff reachable from rep via a,b only
side={}
for f in range(nF):
    x=rep[f];q=[x];S={x}
    for y in q:
        for i in (0,1):
            z=R[i][y]
            if z not in S:S.add(z);q.append(z)
    for y in S: side[y]=0
for x in range(n):
    if x not in side: side[x]=1
d2=[[0]*nE for _ in range(nF)]
seenE=set()
for x in range(n):
    e=E[x]
    if e in seenE:continue
    seenE.add(e);z=x
    for step in range(12):
        if step%2==0: z=R[2][z]
        else:
            f=F[z];sgn=1 if side[z]==0 else -1;d2[f][e]+=sgn;z=R[3][z]
    assert z==x
D1=Matrix(d1);D2=Matrix(d2)
print('d1*d2 == 0:',(D1*D2).is_zero_matrix)
r1=D1.rank();r2=D2.rank()
snf=smith_normal_form(D2,domain=ZZ)
inv=[abs(snf[i,i]) for i in range(min(snf.shape)) if snf[i,i]!=0]
print('b1 =',nF-r1-r2,' torsion invariants:',[d for d in inv if d>1])
print('Euler char of dual spine', nT-nF+nE)
