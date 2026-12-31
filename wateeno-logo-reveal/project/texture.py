"""Phone screen: the Wateeno home feed redrawn as clean UI (HTML -> Chromium) -> frames/tex.png and tex_on.png (post liked + shared).
assets/post.png is the calligraphy post, cropped from the app screenshot."""
import json, subprocess, os
from common import *
TW,TH=1080,2307
def d(rs,s,cx,cy): return ''.join('M'+'L'.join(f'{cx+x*s:.1f} {cy+y*s:.1f}' for x,y in r)+'Z' for r in rs)
WR=list(LOGO['W'].values()); WM=[r for l in LOGO['word'] for r in l]
w=lambda z,col='#0b0b0c':f'<svg viewBox="-60 -60 120 120" width="{z}" height="{z}"><path fill-rule="evenodd" fill="{col}" d="{d(WR,86,0,0)}"/></svg>'
wm=lambda z:f'<svg viewBox="-50 -11 100 22" width="{z}"><path fill-rule="evenodd" fill="#fff" d="{d(WM,100,0,0)}"/></svg>'
I=lambda p,z=60,st=2,fill='none',col='currentColor':f'<svg viewBox="0 0 24 24" width="{z}" height="{z}" fill="{fill}" stroke="{col}" stroke-width="{st}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
HEART='<path d="M12 20.5C5 15.5 2.5 12 2.5 8.3 2.5 5.4 4.7 3.5 7.2 3.5c2 0 3.7 1 4.8 3 1.100-2 2.800-3 4.800-3 2.500 0 4.700 1.900 4.700 4.800 0 3.700-2.500 7.200-9.500 12.200z"/>'
CHAT='<path d="M3 4h18v13.500H8L3 21z"/><path d="M8 10.800h.01M12 10.800h.01M16 10.800h.01" stroke-width="2.600"/>'
REP='<path d="M5 13V7h13M15 3.500 18.500 7 15 10.500M19 11v6H6M9 13.500 5.500 17 9 20.500"/>'
SEND='<path d="M3 4l18.500 8L3 20l2.500-8zM5.500 12h9"/>'
MIC='<rect x="9" y="2.500" width="6" height="11.500" rx="3" fill="currentColor"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0M12 18v3.500"/>'
GLOBE='<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3.500 3 3.500 15 0 18M12 3c-3.500 3-3.500 15 0 18"/>'
BELL='<path d="M6 16V10.500a6 6 0 0 1 12 0V16l2 2.500H4zM10 21h4M12 4.500V3"/>'
def person(a,b,c): return f'<svg viewBox="0 0 100 100" width="100%" height="100%"><defs><linearGradient id="{a[1:]}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient></defs><rect width="100" height="100" fill="url(#{a[1:]})"/><circle cx="50" cy="42" r="17" fill="{c}"/><path d="M14 104c2-30 18-39 36-39s34 9 36 39z" fill="{c}"/></svg>'
def page(on):
    st=lambda inner,name,ring:f'<div class="st"><div class="ring" style="background:{ring}"><div class="av">{inner}</div></div><span>{name}</span></div>'
    act=lambda ic,n,c='':f'<div class="a" style="{c}">{ic}<b>{n}</b></div>'
    nav=lambda ic,n,c='':f'<div class="n {c}">{ic}<span>{n}</span></div>'
    A='file://'+HERE+'/assets/'
    story=lambda f,n,x:f'<div class="x st" style="left:{x-122}px;top:290px"><div class="ring" style="background:linear-gradient(135deg,#2aa7d6,#123c66);padding:5px"><div class="av" style="border:0;background:#000 url({A}{f}) center/cover"></div></div><span class="f">{n}</span></div>'
    return f'''<!doctype html><meta charset=utf8><style>
@font-face{{font-family:Ar;src:url({A}ibm-plex-sans-arabic-arabic-500-normal.woff2);font-weight:500}}@font-face{{font-family:Ar;src:url({A}ibm-plex-sans-arabic-arabic-700-normal.woff2);font-weight:700}}
*{{box-sizing:border-box;margin:0}}body{{width:{TW}px;height:{TH}px;background:#000;color:#fff;font:500 34px Inter,Ar;font-family:Inter,Ar;overflow:hidden;position:relative}}svg{{display:block}}
i{{width:20px;height:20px;border-radius:50%;background:#ff3b3b;margin-left:10px}}.x{{position:absolute!important}}.f{{display:flex;align-items:center}}
.st{{width:244px;display:flex;flex-direction:column;align-items:center;gap:16px;font-size:33px;color:#e9e9ec;flex:none}}.ring{{width:212px;height:212px;border-radius:50%;padding:7px;position:relative}}.av{{width:100%;height:100%;border-radius:50%;overflow:hidden;border:7px solid #000;background:#fff;display:grid;place-items:center}}
.card{{background:linear-gradient(#1f1f22,#18181a);border-radius:54px}}
.btn{{flex:1;height:108px;border-radius:32px;border:2.500px solid #6d5720;background:linear-gradient(#3a3018,#2a2414);justify-content:center;gap:20px;font-size:37px;color:#f6efd9}}.btn svg{{color:#ffc62e}}
.a{{display:flex;align-items:center;gap:16px;font-size:38px}}.n{{flex:1;display:flex;flex-direction:column;align-items:center;gap:8px;font-size:29px;color:#a9a9ae}}
.mini{{width:70px;height:70px;border-radius:50%;overflow:hidden;border:5px solid #ff3b5c;margin-left:-22px}}
</style><body>
<div class="x" style="left:92px;top:40px;font:700 43px Inter">9:41</div>
<div class="x f" style="right:78px;top:44px;gap:14px"><svg width="54" height="38">{''.join(f'<rect x="{i*14}" y="{26-i*8}" width="10" height="{12+i*8}" rx="3" fill="#fff"/>' for i in range(4))}</svg>{I('<path d="M2.500 9.500a14 14 0 0 1 19 0M6 13.200a9 9 0 0 1 12 0M9.500 16.800a4 4 0 0 1 5 0"/>',50,2.800)}<svg width="74" height="38"><rect x="2" y="3" width="62" height="32" rx="10" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="3"/><rect x="7" y="8" width="46" height="22" rx="6" fill="#fff"/><rect x="67" y="13" width="5" height="12" rx="2.500" fill="#fff" opacity=".5"/></svg></div>
<div class="x" style="left:390px;top:30px;width:300px;height:84px;border-radius:42px;background:#000;box-shadow:0 0 0 2px #0d0d0f"><div style="position:absolute;right:26px;top:26px;width:32px;height:32px;border-radius:50%;background:radial-gradient(#27305a,#0a0b14 60%)"></div></div>
<div class="x f" style="left:56px;top:164px;width:150px;height:76px;border-radius:38px;background:linear-gradient(100deg,#ffc83d,#ff8a1f);justify-content:center;gap:16px">{I(GLOBE,46,2)}{I('<path d="M8 9l4-4 4 4M8 15l4 4 4-4"/>',34,2.600)}</div>
<div class="x" style="left:390px;top:166px">{wm(300)}</div><div class="x" style="right:66px;top:164px">{I(BELL,76,1.700)}</div>
<div class="x f" style="left:44px;top:290px;gap:36px">
{st(w(128),'قصة','#3a3a3f').replace('</div></div><span>','</div><div style="position:absolute;right:2px;bottom:2px;width:64px;height:64px;border-radius:50%;background:linear-gradient(135deg,#ffc83d,#ff8a1f);border:6px solid #000;display:grid;place-items:center">'+I('<path d="M12 5v14M5 12h14"/>',38,3.200)+'</div></div><span>',1)}
{st(f'<div style="width:100%;height:100%;background:radial-gradient(circle at 28% 22%,#ffb02e,#7a3d08 38%,#0d0906 66%);display:grid;place-items:center">{I(MIC,100,2)}</div>','المنصات','linear-gradient(135deg,#ffd257,#ff8a1f)').replace('</div></div><span>','</div><div style="position:absolute;right:-14px;top:-4px;background:linear-gradient(100deg,#ff2d6b,#ff5a36);border-radius:20px;font:800 29px Inter;padding:7px 17px;border:5px solid #000">LIVE</div></div><span>',1)}
</div>{story('story1.png','control<i></i>',711)}{story('story2.png','عـمـر',1012)}<div></div>
<div class="x card" style="left:22px;right:22px;top:604px;height:486px;padding:30px 32px">
<div class="f" style="gap:22px"><div style="width:140px;height:140px;border-radius:50%;background:#fff;display:grid;place-items:center">{w(94)}</div><div class="f" dir="rtl" style="flex:1;height:106px;border-radius:53px;border:3px solid #ececf0;background:#2a2a2e;padding:0 46px;font-size:38px;color:#9b9ba2;justify-content:flex-end">بماذا تفكر؟</div></div>
<div class="f" style="gap:22px;margin-top:28px"><div class="btn f">{I('<rect x="3" y="4" width="18" height="16" rx="3" fill="currentColor" stroke="none"/><path d="M5.500 17l4.500-5 3 3 2-2 3.500 4z" fill="#2a2414" stroke="none"/>',56)}صورة</div><div class="btn f">{I('<rect x="2.500" y="6" width="13" height="12" rx="3" fill="currentColor" stroke="none"/><path d="M17 11l5-3.500v9L17 13z" fill="currentColor" stroke="none"/>',56)}فيديو</div><div class="btn f">{I('<path d="M12 5v14M5 12h14"/>',52,2.800)}إنشاء</div></div>
<div class="f" style="justify-content:center;margin-top:26px"><div class="mini">{person('#8a8f99','#33363d','#111')}</div><div class="mini">{person('#e5b9a5','#7a3f3a','#2a1210')}</div><div class="f" style="width:330px;height:78px;border-radius:39px;background:linear-gradient(#a98a2f,#7d6420);border:3px solid #d9b23c;justify-content:center;gap:14px;color:#ffe08a;font:700 34px Inter;box-shadow:0 0 30px #d9b23c55;margin-left:-10px;z-index:2">{I('<path d="M4 10v4M8 6v12M12 3v18M16 7v10M20 10v4"/>',44,2.200)}5</div><div class="mini" style="margin-left:-10px">{person('#4d4338','#17120d','#000')}</div><div class="mini">{person('#3a3a46','#0c0c12','#55556a')}</div></div>
<div class="f" style="justify-content:center;gap:22px;margin-top:24px"><div style="width:34px;height:12px;border-radius:6px;background:#ffc62e"></div><div style="width:12px;height:12px;border-radius:6px;background:#55555b"></div></div>
</div>
<div class="x card" style="left:0;right:0;top:1114px;height:966px;border-radius:44px">
<div class="f" style="height:176px;padding:0 34px;gap:26px"><div style="width:118px;height:118px;border-radius:50%;background:#fff;display:grid;place-items:center">{w(78)}</div><div><div class="f" style="font:700 42px Inter;gap:12px">wateeno<svg viewBox="0 0 24 24" width="40" height="40"><path fill="#fff" d="{'M'+'L'.join(f'{12+(10.6+.9*math.cos(10*a))*math.cos(a):.2f} {12+(10.6+.9*math.cos(10*a))*math.sin(a):.2f}' for a in [i*math.pi/60 for i in range(120)])}Z"/><path d="M7.500 12.300l3 3 6-6.500" fill="none" stroke="#111" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></svg></div><div class="f" style="font-size:31px;color:#9b9ba2;margin-top:8px;gap:10px">Sep 14 · {I(GLOBE,30,2)}</div></div>
<div class="f" dir="rtl" style="margin-left:auto;height:88px;border-radius:44px;border:3px solid #57575d;padding:0 34px;gap:14px;font-size:35px;font-weight:700">تتابعه{I('<path d="M5 12.500l4.500 4.500L19 7.500"/>',40,2.800,col='#35c46a')}</div><div style="font:800 52px Inter;color:#b9b9be;letter-spacing:2px;margin-top:-22px">...</div></div>
<div style="height:640px;background:#f1f1f1 url({A}post.png) center/100% 100%"></div>
<div class="f" style="height:150px;justify-content:space-between;padding:0 74px">{act(I(HEART,78,1.900,'#ff2b45','#ff2b45') if on else I(HEART,78,1.900),'348' if on else '347')}{act(I(CHAT,68,1.900),'43')}{act(I(REP,72,2),'45')}{act(I(SEND,72,1.900),'7' if on else '6','color:#ffc62e' if on else '')}</div></div>
<div class="x" style="left:0;right:0;bottom:0;height:300px;background:linear-gradient(#0000,#000 55%)"></div>
<div class="x f" style="left:44px;right:44px;bottom:52px;height:158px;border-radius:79px;border:3px solid #cfcfd4aa;background:#141416ee;padding:0 16px">
<div class="n" style="color:#2b95ff;background:linear-gradient(#3a3a3f,#26262a);border-radius:62px;height:126px;justify-content:center">{I('<path d="M12 3l2.200 6.300L20.500 12l-6.300 2.200L12 21l-2.200-6.800L3.500 12l6.300-2.700z" fill="currentColor"/>',56,1)}<span>الرئيسية</span></div>{nav(I('<circle cx="12" cy="12" r="9"/><path d="M10 8.500v7l5.500-3.500z" fill="currentColor"/>',56,1.800),'المقاطع')}{nav(I('<circle cx="10.500" cy="10.500" r="7"/><path d="M16 16l5 5"/>',56,2),'البحث')}{nav(I('<path d="M21 3L3 10.500l7 3.500 3.500 7z"/>',56,1.800),'الدردشات')}<div class="n"><div style="width:104px;height:104px;border-radius:50%;background:#fff;display:grid;place-items:center">{w(70)}</div></div></div>
<div class="x" style="left:360px;width:360px;bottom:18px;height:11px;border-radius:6px;background:#fff"></div>'''
if __name__=='__main__':
    os.makedirs(HERE+'/frames',exist_ok=True)
    for on,n in((0,'tex'),(1,'tex_on')): open(f'{HERE}/frames/{n}.html','w').write(page(on))
    js="const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});for(const n of['tex','tex_on']){await p.goto('file://%s/frames/'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:'%s/frames/'+n+'.png'})}await b.close()})()"%(TW,TH,HERE,HERE)
    subprocess.run(['node','-e',js],check=True)
