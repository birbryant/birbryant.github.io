import json,sys
G=json.load(open(sys.argv[1]));n=G['n'];R=G['R'];L=G['L']
def sub(ids):
    H={0};fr=[0]
    while fr:
        nf=[]
        for x in fr:
            for i in ids:
                y=R[i][x]
                if y not in H:H.add(y);nf.append(y)
        fr=nf
    return H
names='abcd'
for ids,full in [((0,1,2),24),((0,1,3),12),((0,2,3),24),((1,2,3),None),((0,1),6),((1,2),6),((2,3),12),((0,2),4),((0,3),4),((1,3),4)]:
    print(''.join(names[i] for i in ids),len(sub(ids)),'(faithful order %s)'%full)
# parity: is there a hom G->Z2 sending each generator to 1?
par=[-1]*n;par[0]=0;q=[0];ok=True
for x in q:
    for i in range(4):
        y=R[i][x]
        if par[y]<0:par[y]=1-par[x];q.append(y)
        elif par[y]!=1-par[x]:ok=False
print('Lambda orientation-preserving (parity well defined on G):',ok)
