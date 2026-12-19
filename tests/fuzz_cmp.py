import json,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import suivi_fusion as S
pairs=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'_build','pairs.json'))); js=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'_build','out_js.json')))
bad=0;idem=0;comm=0;ex=[]
for (a,b),j in zip(pairs,js):
    p=S.fusionner(a,b)
    if S.canon(p)!=S.canon(j): bad+=1
    if S.canon(S.fusionner(p,p))!=S.canon(p): idem+=1
    q=S.fusionner(b,a)
    for k in ('suivi','defis','carnets'):
        if S.canon(p[k])!=S.canon(q[k]): comm+=1;ex.append((k,p[k],q[k]));break
    if S.canon(S.fusionner(p,a))!=S.canon(p) or S.canon(S.fusionner(p,b))!=S.canon(p): idem+=1;ex.append(('idem',p,a))
print('paires',len(pairs),'| JS≠Python :',bad,'| non-idempotent :',idem,'| non-commutatif :',comm)
if ex:
    k,x,y=ex[0]
    if k=='idem': print('idem exemple, clés différentes:',[kk for kk in x if S.canon(x[kk])!=S.canon(S.fusionner(x,y)[kk])])
    else:
        xs={d['id']:d for d in x} if k=='defis' else None
        if xs:
            ys={d['id']:d for d in y}
            for i in xs:
                if S.canon(xs[i])!=S.canon(ys[i]): print(k,i,S.canon(xs[i])[:400]);print(S.canon(ys[i])[:400]);break
        else: print(k,S.canon(x)[:300],S.canon(y)[:300])
