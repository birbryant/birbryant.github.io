# [3,3,6] via anti-Mobius maps over Z[w]/m.  element = (matrix over R, eps)  ; R elems (x,y)= x + y w, w^2 = -1 - w
import sys, itertools, json
m=int(sys.argv[1]); CAP=int(sys.argv[2]) if len(sys.argv)>2 else 400000
def rm(p,q): # (a+bw)(c+dw) = ac + (ad+bc)w + bd w^2 = ac-bd + (ad+bc-bd) w
    a,b=p;c,d=q;return ((a*c-b*d)%m,(a*d+b*c-b*d)%m)
def ra(p,q): return ((p[0]+q[0])%m,(p[1]+q[1])%m)
def conj(p): a,b=p; return ((a-b)%m,(-b)%m)   # conj(w)=w^2=-1-w
R=[(x,y) for x in range(m) for y in range(m)]
one=(1,0);zero=(0,0)
units=[u for u in R if any(rm(u,v)==one for v in R)]
def mmul(A,B): return (ra(rm(A[0],B[0]),rm(A[1],B[2])),ra(rm(A[0],B[1]),rm(A[1],B[3])),ra(rm(A[2],B[0]),rm(A[3],B[2])),ra(rm(A[2],B[1]),rm(A[3],B[3])))
def canon(A): return min(tuple(rm(u,x) for x in A) for u in units)
def mul(X,Y):
    A,e=X;B,f=Y
    if e: B=tuple(conj(x) for x in B)
    return (canon(mmul(A,B)),e^f)
mw=lambda x:x%m
# generators: a: z->1/conj z ; b: z-> 1 - conj z ; c: z-> -w^2 conj z ; d: z-> conj z
w2=((-1)%m,(-1)%m)        # w^2 = -1-w
negw2=(1,1)               # -w^2 = 1+w
a=(canon((zero,one,one,zero)),1)
b=(canon((((-1)%m,0),one,zero,one)),1)
c=(canon((negw2,zero,zero,one)),1)
d=(canon((one,zero,zero,one)),1)
GEN=[a,b,c,d]
E=(canon((one,zero,zero,one)),0)
L=[E];I={E:0}
for x in L:
    for g in GEN:
        y=mul(x,g)
        if y not in I:
            I[y]=len(L);L.append(y)
            if len(L)>CAP: print('m',m,'too big');sys.exit()
def sub(ids):
    H={E};fr=[E]
    while fr:
        nf=[]
        for x in fr:
            for i in ids:
                y=mul(x,GEN[i])
                if y not in H:H.add(y);nf.append(y)
        fr=nf
    return H
def order(x):
    k=1;y=x
    while y!=E:y=mul(y,x);k+=1
    return k
n=len(L);C=sub([0,1,2]);VF=sub([1,2,3])
print('m',m,'|G|',n,'orders ab bc cd ac ad bd',[order(mul(GEN[i],GEN[j])) for i,j in [(0,1),(1,2),(2,3),(0,2),(0,3),(1,3)]],'|cell|',len(C),'cells',n//len(C),'|vertex stab|',len(VF),'cusp triangles',len(VF)//6,'cusps',n//len(VF))
# twist region (rule A) sticker count; expect 1+8+36+52=97
K=[C,sub([0,1]),sub([0,2]),sub([1,2])]
S=[C,sub([0,1,3]),sub([0,2,3])]
def prod(A,B): return {mul(x,y) for x in A for y in B}
CD=sub([2,3])
moves=[C,prod(C,S[1]),prod(C,S[2]),prod(prod(C,CD),K[3])]
cnt=[len(M)//len(K[t]) for t,M in enumerate(moves)]
print('region stickers',cnt,sum(cnt),'(97 if embedded)')
if len(sys.argv)>3:
    R_=[[I[mul(x,g)] for x in L] for g in GEN];Lt=[[I[mul(g,x)] for x in L] for g in GEN]
    cell=[-1]*n;k=0
    for i,x in enumerate(L):
        if cell[i]<0:
            for cc in C: cell[I[mul(x,cc)]]=k
            k+=1
    mv=[''.join('1' if x in M else '0' for x in L) for M in moves]
    json.dump(dict(n=n,R=R_,L=Lt,cell=cell,ncell=k,move=mv),open(sys.argv[3],'w'),separators=(',',':'))
    print('saved')
