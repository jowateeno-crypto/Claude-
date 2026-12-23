import uharfbuzz as hb, json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
F='node_modules/@fontsource/%s/files/%s-arabic-%s-normal.woff2'
fonts={'A':('alexandria','900'),'L':('lalezar','400'),'C':('cairo','900'),'R':('rubik','900'),'M':('alexandria','600')}
T='\u0640'
words={'soon':('قري'+T+'بًا','A'),'update':('تحدي'+T+'ث','A'),'new':('جديد','A'),'changes':('تغييرات','A'),'changesL':('تغييرات','L'),'changesC':('تغييرات','C'),'changesR':('تغييرات','R'),
'special':('ممي'+T+'زة','A'),'games':('ألعاب','A'),'newf':('جديدة','A'),'surp':('مفاجآت','A'),'sweet':('حل'+T+'وة','A'),'wait':('التحديث الجديد','M'),'soon2':('قري'+T+'بًا','A'),'inn':('في','A')}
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
