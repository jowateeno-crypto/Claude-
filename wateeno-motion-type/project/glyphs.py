# shapes Arabic with HarfBuzz and exports per-letter outlines at light+black weights (point-compatible → weight can animate)
import uharfbuzz as hb,json,io
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont as inst
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.qu2cuPen import Qu2CuPen
SRC='node_modules/@fontsource-variable/alexandria/files/alexandria-arabic-wght-normal.woff2'
def mk(w): f=TTFont(SRC); f.flavor=None; f=inst(f,{'wght':w}); b=io.BytesIO(); f.save(b); return f,b.getvalue()
W=[mk(w) for w in(200,900)]
P=['لنكون','بل','التطبيق','بالكامل','ننقل التطبيق','إلى سيرفر','استجابة أخف','نعتذر','عن التوقف','ونشكركم','على صبركم','عطلاً','وتينو','متوقف','مؤقتاً','ليس عطلاً','عطل؟','عطل','ليس','بل','انتقال','ننقل','كل شيء','ننقل كل شيء','إلى','سيرفر','جديد','سيرفر جديد','إلى سيرفر جديد','لماذا؟','ليش؟','لأنه','أسرع','أوسع','أثبت','أقوى','أفكار جديدة','مميزات جديدة','تجارب جديدة','وأشياء أكثر','أفكار','مميزات','تجارب','جديدة','ويفتح الباب لـ','ويفتح لنا الباب','قريباً','بإذن الله','يعود قريباً','وتينو يعود قريباً','نعتذر عن التوقف','ونشكركم على صبركم','نعتذر عن التوقف، ونشكركم على صبركم','استجابة أخف وأسرع','مساحة أكبر للنمو','استقرار أعلى','في كل لمسة','تكبر معكم','لأيام أطول','تخيّل','القادم','القادم أجمل','مؤقتاً فقط','لكن','السبب','ماذا سيتغيّر؟','ونجهّز لكم','والآن','نجهّز','التوقف مؤقت','ـ','من هنا','لحظة','لحظة...','ليست النهاية','بداية جديدة']
O={}
upm=W[0][0]['head'].unitsPerEm
for p in dict.fromkeys(P):
    runs=[]
    for f,b in W:
        face=hb.Face(b);font=hb.Font(face);bf=hb.Buffer();bf.add_str(p);bf.guess_segment_properties();hb.shape(font,bf,{'kern':True})
        gs=f.getGlyphSet();cm=f.getGlyphOrder();x=0;L=[]
        for i,q in zip(bf.glyph_infos,bf.glyph_positions):
            pen=DecomposingRecordingPen(gs);gs[cm[i.codepoint]].draw(pen);d=[]
            for op,a in pen.value:
                if op=='moveTo':d.append(['M',*a[0]]);st=a[0]
                elif op=='lineTo':d.append(['L',*a[0]])
                elif op=='qCurveTo':
                    pts=list(a)
                    if pts[-1] is None: raise SystemExit('implied')
                    for j in range(len(pts)-1):
                        c=pts[j]; e=pts[j+1] if j==len(pts)-2 else((pts[j][0]+pts[j+1][0])/2,(pts[j][1]+pts[j+1][1])/2); d.append(['Q',*c,*e])
                elif op=='curveTo':d.append(['C',*[v for z in a for v in z]])
                else:d.append(['Z'])
            L.append(dict(n=cm[i.codepoint],c=i.cluster,x=x+q.x_offset,y=q.y_offset,a=q.x_advance,d=d));x+=q.x_advance
        runs.append((L,x))
    (A,wa),(B,wb)=runs
    ok=len(A)==len(B) and all(len(u['d'])==len(v['d']) and all(m[0]==n[0] for m,n in zip(u['d'],v['d'])) for u,v in zip(A,B))
    # group marks/dots with their base letter by cluster
    O[p]=dict(ok=ok,w=[wa,wb],g=[dict(c=u['c'],x=[u['x'],v['x']],y=[u['y'],v['y']],a=[u['a'],v['a']],d=[u['d'],v['d']]) for u,v in zip(A,B)])
    if not ok: print('incompatible',p)
    if any(u['n']=='.notdef' for u in A): print('missing',p)
json.dump(dict(upm=upm,t=O),open('glyphs.json','w'),ensure_ascii=False); print(upm,len(O),[ (g['a'],[v for v in g['d'][1]][:5]) for g in O['ـ']['g']])
