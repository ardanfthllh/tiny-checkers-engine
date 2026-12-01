import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
D=((1,-1),(1,1),(-1,-1),(-1,1))
# No transposition table: a TT keyed (board, side, depth) corrupted deep searches.
LIM=16000
N=[0]
class Ab(Exception): pass
def parse(p):
 b=bytearray(64)
 for i,c in enumerate(p.split()[0]):
  r=i//4;f=(i%4)*2+(r&1);b[r*8+f]=".bBwW".index(c)
 return b
def jump(b,i,s,path,out):
 r,f=i//8,i%8;p=b[i];K=p%2==0;a=0
 for dr,df in D:
  if not K and dr!=s: continue
  nr,nf=r+dr,f+df;lr,lf=r+2*dr,f+2*df
  if 0<=nr<8 and 0<=nf<8 and 0<=lr<8 and 0<=lf<8:
   j=nr*8+nf;k=lr*8+lf;q=b[j]
   if q and (q<3)!=(s>0) and not b[k]:
    b[i]=0;b[j]=0;b[k]=p;a=1
    if p%2 and (lr==7 if s>0 else lr==0): out.append(path+[k])
    else: jump(b,k,s,path+[k],out)
    b[i]=p;b[j]=q;b[k]=0
 if not a and len(path)>1: out.append(path)
def gen(b,s):
 caps=[];qui=[]
 for i,p in enumerate(b):
  if not p or (p<3)!=(s>0): continue
  K=p%2==0;r,f=i//8,i%8;cap=0
  for dr,df in D:
   if not K and dr!=s: continue
   nr,nf=r+dr,f+df
   if 0<=nr<8 and 0<=nf<8:
    j=nr*8+nf;q=b[j]
    if not q: qui.append([i,j])
    elif (q<3)!=(s>0):
     lr,lf=r+2*dr,f+2*df
     if 0<=lr<8 and 0<=lf<8 and not b[lr*8+lf]: cap=1
  if cap:
   t=[];jump(b,i,s,[i],t);caps+=t
 return caps or qui
def appl(b,path):
 nb=bytearray(b);p=nb[path[0]];nb[path[0]]=0
 for a,z in zip(path,path[1:]):
  if abs(z//8-a//8)==2: nb[(a+z)//2]=0
 e=path[-1]
 if p==1 and e//8==7: p=2
 if p==3 and e//8==0: p=4
 nb[e]=p;return nb
def ev(b):
 t=0
 for i,p in enumerate(b):
  if p:
   r=i//8;f=i%8;c=min(f,7-f)
   if p%2: v=100+(r*5 if p==1 else (7-r)*5)+2*c+(5 if (p==1 and r==0) or (p==3 and r==7) else 0)
   else: v=200+2*c+2*min(r,7-r)
   t+=v if p<3 else -v
 return t
def sr(b,s,d,a,be,pl,q):
 N[0]+=1
 if N[0]>LIM: raise Ab
 ms=gen(b,s)
 if not ms: return -99999+pl
 cap=abs(ms[0][1]//8-ms[0][0]//8)==2
 if d<=0 and (not cap or q<=0): return s*ev(b)
 ms.sort(key=lambda m:(-len(m),-(m[-1]//8==7 if s>0 else m[-1]//8==0)))
 v=-999999
 for m in ms:
  nd=d-1 if d>0 else 0;nq=q-1 if d<=0 else q
  x=-sr(appl(b,m),-s,nd,-be,-a,pl+1,nq)
  if x>v: v=x
  if v>a: a=v
  if a>=be: break
 return v
def bestmove(b,s):
 ms=gen(b,s)
 if len(ms)==1: return ms[0]
 N[0]=0;bm=ms[0]
 for d in range(1,11):
  try:
   a=-999999
   for m in ms:
    x=-sr(appl(b,m),-s,d-1,-999999,-a,1,16)
    if x>a: a=x;bm=m
  except Ab: break
 return bm
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x: return json.load(x)
 except urllib.error.HTTPError as e: sys.exit(p+" "+str(e.code))
def sq(path): return "".join(F[i%8]+str(i//8+1) for i in path)
while 1:
 g=post("/game",{})
 if g.get("status")=="done": break
 while g.get("status")=="your_move":
  s=1 if g["colour"]=="black" else -1
  m=bestmove(parse(g["position"]),s)
  mv=sq(m)
  if mv not in g["legal_moves"]: mv=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":mv})
 print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
