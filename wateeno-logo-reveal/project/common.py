import json, math, os
HERE=os.path.dirname(os.path.abspath(__file__)); LOGO=json.load(open(HERE+'/logo.json'))
FPS=30; W,H=1080,1920
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def p(t,a,b): return clamp((t-a)/(b-a))
def lerp(a,b,k): return a+(b-a)*k
def out(k,n=4): return 1-(1-k)**n
def inn(k,n=3): return k**n
def io(k,n=3): return .5*(2*k)**n if k<.5 else 1-.5*(2-2*k)**n
def back(k,s=1.6): k-=1; return 1+(s+1)*k**3+s*k*k
def spring(x,f=2.2,d=7.): return 1-math.exp(-d*x)*math.cos(2*math.pi*f*x) if x>0 else 0.
