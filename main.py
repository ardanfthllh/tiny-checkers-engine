import json,os,sys,urllib.request,urllib.error
# Env endpoint; stop clearly without one.
URL=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
FN="abcdefgh"
DG=((1,-1),(1,1),(-1,-1),(-1,1))
# Node budget per move: a count, never a clock, so replays repeat.
# No transposition table on purpose: one keyed on board+side+depth
# corrupted deep searches, so the search stays table-free.
LIM=16000
CNT=[0]
class Over(Exception): pass
def inside(rk,fl): return 0<=rk<8 and 0<=fl<8
def parse(pos):
 bd=bytearray(64);tok=pos.split()[0]
 for i,ch in enumerate(tok):
  rk=i//4;fl=(i%4)*2+(rk&1);bd[rk*8+fl]=".bBwW".index(ch)
 return bd
def jumps(bd,ix,sd,pth,out):
 rk=ix//8;fl=ix%8;pc=bd[ix];kg=pc%2==0;hit=0
 for dr,df in DG:
  if not kg and dr!=sd: continue
  mr=rk+dr;mf=fl+df;lr=rk+2*dr;lf=fl+2*df
  if not inside(mr,mf) or not inside(lr,lf): continue
  mid=mr*8+mf;land=lr*8+lf;vic=bd[mid]
  if not vic or (vic<3)==(sd>0) or bd[land]: continue
  bd[ix]=0;bd[mid]=0;bd[land]=pc;hit=1
  last=7 if sd>0 else 0
  if pc%2 and lr==last: out.append(pth+[land])
  else: jumps(bd,land,sd,pth+[land],out)
  bd[ix]=pc;bd[mid]=vic;bd[land]=0
 if not hit and len(pth)>1: out.append(pth)
def gen(bd,sd):
 caps=[];qui=[]
 for ix,pc in enumerate(bd):
  if not pc or (pc<3)!=(sd>0): continue
  rk=ix//8;fl=ix%8;kg=pc%2==0
  jumps(bd,ix,sd,[ix],caps)
  for dr,df in DG:
   if not kg and dr!=sd: continue
   nr=rk+dr;nf=fl+df
   if inside(nr,nf) and not bd[nr*8+nf]: qui.append([ix,nr*8+nf])
 return caps or qui
def appl(bd,pth):
 nb=bytearray(bd);pc=nb[pth[0]];nb[pth[0]]=0
 for a,z in zip(pth,pth[1:]):
  if abs(z//8-a//8)==2: nb[(a+z)//2]=0
 last=pth[-1]
 if pc==1 and last//8==7: pc=2
 if pc==3 and last//8==0: pc=4
 nb[last]=pc;return nb
def ev(bd):
 tot=0
 for ix,pc in enumerate(bd):
  if not pc: continue
  rk=ix//8;fl=ix%8;ctr=min(fl,7-fl)
  if pc%2:
   adv=rk*5 if pc==1 else (7-rk)*5
   home=5 if (pc==1 and rk==0) or (pc==3 and rk==7) else 0
   val=100+adv+2*ctr+home
  else: val=200+2*ctr+2*min(rk,7-rk)
  tot+=val if pc<3 else -val
 return tot
def sr(bd,sd,dp,al,be,pl,q):
 CNT[0]+=1
 if CNT[0]>LIM: raise Over
 mvs=gen(bd,sd)
 if not mvs: return -99999+pl
 fst=mvs[0];cap=abs(fst[1]//8-fst[0]//8)==2
 if dp<=0 and (not cap or q<=0): return sd*ev(bd)
 last=7 if sd>0 else 0
 mvs.sort(key=lambda mv:(-len(mv),-(mv[-1]//8==last)))
 val=-999999
 for mv in mvs:
  nd=dp-1 if dp>0 else 0;nq=q-1 if dp<=0 else q
  x=-sr(appl(bd,mv),-sd,nd,-be,-al,pl+1,nq)
  if x>val: val=x
  if val>al: al=val
  if al>=be: break
 return val
def bestmove(bd,sd):
 mvs=gen(bd,sd)
 if len(mvs)==1: return mvs[0]
 CNT[0]=0;bm=mvs[0]
 for dp in range(1,11):
  try:
   al=-999999
   for mv in mvs:
    x=-sr(appl(bd,mv),-sd,dp-1,-999999,-al,1,16)
    if x>al: al=x;bm=mv
  except Over: break
 return bm
def post(path,body):
 r=urllib.request.Request(URL+path,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x: return json.load(x)
 except urllib.error.HTTPError as e: sys.exit(path+" "+str(e.code))
def sq(pth): return "".join(FN[i%8]+str(i//8+1) for i in pth)
while 1:
 g=post("/game",{})
 if g.get("status")=="done": break
 while g.get("status")=="your_move":
  sd=1 if g["colour"]=="black" else -1
  mv=bestmove(parse(g["position"]),sd);txt=sq(mv)
  if txt not in g["legal_moves"]: txt=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":txt})
 print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
print("done",g.get("wins"),g.get("draws"),g.get("losses"),file=sys.stderr)
