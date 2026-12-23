import uharfbuzz as hb, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
F='node_modules/@fontsource/%s/files/%s-arabic-%s-normal.woff2'
fonts={'B':('ibm-plex-sans-arabic','700'),'M':('ibm-plex-sans-arabic','500')}
T='\u0640'
words={'soon':('قري'+T+'بًا','B'),'s1':('شيء كبير في الطريق','M'),'upd':('تحديث','B'),'new':('جديد','B'),'s2':('نجهّزه لكم الآن','M'),
'imp':('تحسينات','B'),'perf':('في الأداء','B'),'s3':('أسرع وأسلس من قبل','M'),'chg':('تغييرات','B'),'spec':('ممي'+T+'زة','B'),'s4':('شكل أجمل وتجربة أحلى','M'),
'gam':('ألعاب','B'),'newf':('جديدة','B'),'s5':('استعدّوا للتحدي','M'),'surp':('مفاجآت','B'),'swt':('حل'+T+'وة','B'),'s6':('ما راح نكشفها الآن','M'),
'fin':('التحديث الجديد','B'),'wait':('ترقّبوا','M')}
out={}
import os
for f in fonts:
    a,w=fonts[f];t=TTFont(F%(a,a,w));t.flavor=None;t.save(f'{f}.ttf')
for k,(s,f) in words.items():
    t=TTFont(f+'.ttf');gs=t.getGlyphSet();upm=t['head'].unitsPerEm
    face=hb.Face(open(f+'.ttf','rb').read());font=hb.Font(face)
    b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(font,b)
    x=0;G=[];S=1000/upm
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        n=t.getGlyphName(i.codepoint);pen=SVGPathPen(gs);gs[n].draw(pen);bp=BoundsPen(gs);gs[n].draw(bp)
        G.append(dict(d=pen.getCommands(),x=(x+p.x_offset)*S,y=p.y_offset*S,a=p.x_advance*S,s=S,b=[v*S for v in (bp.bounds or(0,0,0,0))],t=int(s[i.cluster]==T),c=i.cluster,n=n));x+=p.x_advance
    out[k]=dict(g=G,w=x*S)
    print(k,round(x*S),[(g['n'],round(g['x']),round(g['a']),[round(v) for v in g['b']],g['t']) for g in G])
json.dump(out,open('glyphs.json','w'),ensure_ascii=False)
