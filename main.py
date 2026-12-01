"""Tiny checkers engine: alpha-beta + TT + capture quiescence, house PST eval.
Deterministic: fixed 12000-node budget per move, no clock, no randomness."""
import json as j,os,sys,urllib.request as u,urllib.error as e
E=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
D=((1,-1),(1,1),(-1,-1),(-1,1))
def F(k):
 t=[]
 for i in range(32):
  r=i//4;f=(i%4)*2+r%2;w=[]
  for a,b in D:
   x,y=r+k*a,f+k*b;w.append(x*4+(y>>1) if 0<=x<8 and 0<=y<8 else -1)
  t.append(w)
 return t
S=F(1);J=F(2)
N=[chr(97+(i%4)*2+(i//4)%2)+str(i//4+1) for i in range(32)]
A=[-1,8,4,8,0,0,0,-1,1,5,5,2,4,7,7,3,6,10,10,7,11,14,14,10,15,16,16,16,0,0,0,-1]
K=[-6,0,3,-3,0,6,3,-3,0,6,9,3,6,12,9,3,3,9,12,6,3,9,6,0,-3,3,6,0,-3,3,0,-6]
M=100000;B=12000;I=10**9;n=0;T={}
class O(Exception):pass
def po(p,b):
 q=u.Request(E+p,data=j.dumps(b).encode(),headers={"content-type":"application/json"})
 try:
  with u.urlopen(q) as r:return j.load(r)
 except e.HTTPError as x:sys.exit(f"{p}: HTTP {x.code} {x.read().decode(errors='replace')}")
def pp(p):
 s=p.split()[0];b=[{"b":1,"B":2,"w":3,"W":4}.get(c,0) for c in s]
 return b,0 if p.split()[1]=="b" else 1
def gc(b,s,q,pa,ca,out):
 v=b[q];k=v in(2,4);d=range(4) if k else (0,1) if s==0 else (2,3)
 for z in d:
  m=S[q][z];l=J[q][z]
  if m<0 or l<0 or b[l]:continue
  w=b[m]
  if not w or (w-1)//2==s:continue
  b[q]=0;b[m]=0;b[l]=v;pa.append(l);ca.append(m)
  if not k and l//4==(7 if s==0 else 0):out.append((tuple(pa),tuple(ca)))
  else:
   z0=len(out);gc(b,s,l,pa,ca,out)
   if len(out)==z0:out.append((tuple(pa),tuple(ca)))
  pa.pop();ca.pop();b[l]=0;b[m]=w;b[q]=v
def gn(b,s):
 c=[]
 for q in range(32):
  v=b[q]
  if v and (v-1)//2==s:gc(b,s,q,[q],[],c)
 if c:c.sort(key=lambda m:-len(m[1]));return c
 t=[]
 for q in range(32):
  v=b[q]
  if not v or (v-1)//2!=s:continue
  k=v in(2,4);d=range(4) if k else (0,1) if s==0 else (2,3)
  for z in d:
   y=S[q][z]
   if y>=0 and not b[y]:t.append(((q,y),()))
 return t
def ev(b,s):
 m=p=c=0
 for i,v in enumerate(b):
  if v==1:m+=100;p+=A[i];c+=1
  elif v==2:m+=130;p+=K[i];c+=1
  elif v==3:m-=100;p-=A[31-i];c+=1
  elif v==4:m-=130;p-=K[31-i];c+=1
 t=m*(24-c)//96;w=m+p+t
 return w if s==0 else -w
def ap(b,mv):
 pa,ca=mv;v=b[pa[0]];cv=[];b[pa[0]]=0
 for x in ca:cv.append(b[x]);b[x]=0
 cr=v in(1,3) and pa[-1]//4==(7 if v<3 else 0)
 b[pa[-1]]=v+1 if cr else v
 return v,cv,cr
def un(b,mv,u):
 pa,ca=mv;v,cv,cr=u;b[pa[-1]]=0
 for x,w in zip(ca,cv):b[x]=w
 b[pa[0]]=v
def qs(b,s,al,be,mv=None,pl=0):
 global n;n+=1
 if n>B:raise O()
 if mv is None:mv=gn(b,s)
 if not mv:return -M+pl
 st=ev(b,s)
 if st>=be:return be
 if st>al:al=st
 for m in mv:
  if not m[1]:break
  w=ap(b,m);v=-qs(b,1-s,-be,-al,None,pl+1);un(b,m,w)
  if v>=be:return be
  if v>al:al=v
 return al
def sr(b,s,dp,al,be,pl):
 global n;n+=1
 if n>B:raise O()
 ky=(bytes(b),s);en=T.get(ky)
 if en and en[0]>=dp:
  d0,v0,f0,m0=en
  if f0==0:return v0
  if f0==1 and v0>al:al=v0
  if f0==2 and v0<be:be=v0
  if al>=be:return v0
 mv=gn(b,s)
 if not mv:return -M+pl
 if dp<=0:return qs(b,s,al,be,mv,pl)
 if en and en[3] is not None and en[3] in mv:mv.remove(en[3]);mv.insert(0,en[3])
 bs=-I;bm=None;a=al
 for m in mv:
  w=ap(b,m);v=-sr(b,1-s,dp-1,-be,-a,pl+1);un(b,m,w)
  if v>bs:bs=v;bm=m
  if v>a:a=v
  if a>=be:break
 fl=1 if bs>=be else 2 if bs<=al else 0
 T[ky]=(dp,bs,fl,bm)
 return bs
def bm(b,s):
 global n;mv=gn(b,s)
 if len(mv)==1:return "".join(N[x] for x in mv[0][0])
 bv=mv[0];d=1
 while True:
  n=0
  try:
   cu=None;cv=-I;a=-I
   for m in mv:
    w=ap(b,m);v=-sr(b,1-s,d-1,-I,-a,1);un(b,m,w)
    if v>cv:cv=v;cu=m
    if v>a:a=v
   bv=cu;d+=1
   if d>64:break
  except O:break
 return "".join(N[x] for x in bv[0])
def main():
 while True:
  g=po("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   b,s=pp(g["position"]);g=po("/move",{"game":g["game"],"move":bm(b,s)})
  print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
 print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
if __name__=="__main__":main()
