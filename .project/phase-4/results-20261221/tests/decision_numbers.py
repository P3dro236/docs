"""Calculated values used in decision tables: cache break-even, KV cache, McNemar, closed/open load, OKLCH contrast. usage: python3 decision_numbers.py"""
import math
# cache break-even hit share
for n,w in(('5m',1.25),('1h',2.0)): print(n,(w-1)/(w-.1), [round(h*.1+(1-h)*w,3) for h in(.1,.2,.5,.9)])
# KV
kv=2*32*8*128*2; W=8.03e9*4.9/8/2**30; print('KV/token',kv,'weights',W); 
for c in(4096,8192,16384,32768): print(c,kv*c/2**30, W+kv*c/2**30+1.0)
print('max ctx on 7.5', (7.5-W-1)*2**30/kv)
# McNemar exact
def mc(b,c): n=b+c; return min(1,2*sum(math.comb(n,k) for k in range(max(b,c),n+1))/2**n)
print(mc(14,6), mc(24,6))
# open vs closed loop
def pct(v,p): v=sorted(v); return v[min(len(v)-1,math.ceil(p*len(v))-1)]
S=.1; stall=(30,34); T=60
def fin(t): # start service at t
    if stall[0]<=t<stall[1]: return stall[1]+S
    if t<stall[0]<t+S: return t+S+4
    return t+S
lat=[]
for u in range(10):
    t=0
    while t<T: e=fin(t); lat.append(e-t); t=e
print('closed',len(lat),pct(lat,.5),pct(lat,.99),max(lat))
import heapq
srv=[0]*20; heapq.heapify(srv); lo=[]
for i in range(6000):
    a=i/100; s=max(a,heapq.heappop(srv)); e=fin(s); heapq.heappush(srv,e); lo.append(e-a)
print('open',len(lo),pct(lo,.5),pct(lo,.99),max(lo), sum(x>1 for x in lo))
# oklch contrast
def lum(L,C,h):
    a=C*math.cos(math.radians(h)); b=C*math.sin(math.radians(h))
    l=(L+.3963377774*a+.2158037573*b)**3; m=(L-.1055613458*a-.0638541728*b)**3; s=(L-.0894841775*a-1.291485548*b)**3
    r=4.0767416621*l-3.3077115913*m+.2309699292*s; g=-1.2684380046*l+2.6097574011*m-.3413193965*s; bb=-.0041960863*l-.7034186147*m+1.707614701*s
    c=[min(1,max(0,x)) for x in(r,g,bb)]; clip=min(r,g,bb)<-1e-3 or max(r,g,bb)>1.001
    return .2126*c[0]+.7152*c[1]+.0722*c[2],clip
def cr(x,y): a,b=lum(*x)[0],lum(*y)[0]; return round((max(a,b)+.05)/(min(a,b)+.05),2)
can=[(.985,.002,250),(.16,.006,250)]; rai=[(1,0,0),(.20,.007,250)]
tok=dict(primary=[(.18,.01,250),(.94,.005,250)],muted=[(.46,.01,250),(.72,.008,250)],border=[(.88,.005,250),(.30,.008,250)],focus=[(.50,.18,255),(.75,.13,250)],control=[(.60,.01,250),(.58,.01,250)],disabled=[(.62,.008,250),(.55,.008,250)],action=[(.50,.18,255),(.70,.13,250)],on=[(1,0,0),(.16,.006,250)])
for k,v in tok.items(): print(k,[(cr(v[i],can[i]),cr(v[i],rai[i]),lum(*v[i])[1]) for i in(0,1)])
print('on action',[cr(tok['on'][i],tok['action'][i]) for i in(0,1)])
for k,v in dict(focus=[(.50,.15,255),(.75,.12,250)]).items(): print('NEW',k,[(cr(v[i],can[i]),cr(v[i],rai[i]),lum(*v[i])[1]) for i in(0,1)])
