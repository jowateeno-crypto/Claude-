# Writes sounds/cues.json for the v4 teaser: every sound effect is tied to a named event from ad.html (window.EVENTS).
import json
C = []
def c(ev, f, db, al='peak', **k): d = {'event': ev, 'file': f, 'db': db, 'align': al}; d.update(k); C.append(d)
# 0 cold open
for i in range(3): c(f'shard{i}', 'whoosh-03', -22, pitch=.9 + i * .05); c(f'shard{i}', 'glitch-01', -26, dur=.3)
c('scatter', 'whoosh-05', -18); c('gather', 'whoosh-05', -16, 'start'); c('implode', 'impact-02', -6); c('implode', 'sub-boom-04', -6); c('implode', 'glitch-02', -16, dur=.4)
# 1 title
c('flare', 'whoosh-01', -14); c('logo', 'impact-02', -6); c('logo', 'sparkle-05', -16); c('wordmark', 'sparkle-01', -20)
c('portal', 'whoosh-06', -12, 'start'); c('portalEnd', 'impact-04', -14)
# chapter cards
for k in range(1, 5): c(f'card{k}', 'impact-02', -9); c(f'card{k}', 'whoosh-02', -16); c(f'card{k}', 'sub-boom-05', -13)
# 01
c('macro1', 'whoosh-03', -15); c('orbit1', 'whoosh-01', -13); c('profile', 'whoosh-06', -16); c('search', 'whoosh-02', -16)
for i in range(5): c('search', 'pop-02', -21, offset=.15 + i * .12, pitch=1 + i * .05)
c('rowsIn', 'slide-04', -16); c('srchPhone', 'ui-click-02', -14); c('srchPhone', 'sparkle-02', -20)
# 02 live
c('live', 'whoosh-01', -13); c('liveBadge', 'notification-06', -18); c('tap', 'ui-click-02', -12); c('room', 'slide-05', -16)
c('roomSwipe', 'whoosh-03', -17); c('pad', 'notification-06', -19); c('padTap', 'ui-click-06', -11)
for i in range(3): c(f'count{i}', 'impact-04', -10, pitch=1 + i * .08); c(f'count{i}', 'tick-05', -12)
c('drop', 'impact-02', -4); c('drop', 'sub-boom-04', -5)
# 03 games
for i, (f, db, kw) in enumerate([('whoosh-03', -16, {}), ('whoosh-02', -15, {}), ('impact-04', -13, {'pitch': .9}), ('whoosh-02', -16, {}), ('whoosh-05', -15, {}), ('glitch-02', -17, {'dur': .5}), ('whoosh-06', -15, {'pitch': .85})]):
    c(f'game{i}', f, db, **kw); c(f'chip{i}', 'pop-02', -19, pitch=1 + i * .03)
c('dieRoll', 'ui-click-03', -15); c('dieRoll', 'ui-click-03', -17, offset=.25, pitch=1.15); c('dieRoll', 'ui-click-03', -18, offset=.5, pitch=.9); c('dieLand', 'tick-05', -11)
c('cardLift', 'paper-03', -12); c('cardLand', 'paper-04', -14)
c('striker', 'ui-click-05', -10); c('coinHit', 'pop-04', -11)
c('chess1', 'ui-click-01', -10); c('chess2', 'ui-click-01', -11, pitch=.9); c('chess3', 'ui-click-01', -10, pitch=1.05); c('chess4', 'ui-click-01', -9, pitch=.85); c('chess4', 'pop-04', -14)
shut = ['shutter-01', 'shutter-02', 'shutter-03', 'shutter-04', 'shutter-05', 'shutter-06', 'shutter-02', 'shutter-01']
for i in range(8): c(f'flash{i}', shut[i], -17, 'start', dur=.2, pitch=1 + i * .03)
# leaderboard
c('lb', 'impact-02', -7); c('lb', 'sparkle-02', -14); c('lb', 'pop-03', -15)
# 04 community
c('wall', 'whoosh-01', -15); c('chats', 'notification-04', -19); c('groups', 'notification-01', -21)
c('theme', 'whoosh-02', -17); c('themeWipe', 'whoosh-02', -18); c('moon', 'whoosh-06', -15, 'start')
# coming soon
c('soon', 'sub-boom-01', -12, 'start'); c('panel', 'whoosh-01', -18)
for i in range(6): c(f'svc{i}', 'notification-06', -21, pitch=1 + .04 * i)
c('panelOut', 'whoosh-02', -20); c('soonHit', 'impact-02', -4); c('soonHit', 'sub-boom-04', -6)
# brand
c('brand', 'whoosh-01', -14); c('logo2', 'impact-02', -8); c('logo2', 'sparkle-05', -14); c('wm2', 'whoosh-03', -20); c('cta', 'impact-04', -12); c('cta', 'sparkle-02', -15)
# every word that appears gets its own sound, peaking as the word sharpens (~.08 s after its reveal starts)
W = json.load(open('out/words.json'))
for i, w in enumerate(W):
    e, k, sty, sz = f'word{i}', 1 + (i % 5) * .03, w['sty'], w['size']
    if sz >= 140:  # big single words (hook, تصفّح/تفاعل/اكتشف)
        c(e, 'impact-04', -11, offset=.08, pitch=k); c(e, 'sub-boom-05', -15, offset=.08); c(e, 'whoosh-03', -22, 'end', offset=.08, dur=.3)
    elif sty in ('pill', 'gpill', 'frame'):  # framed keyword lands with a hit + shine
        small = sz < 60
        c(e, 'impact-02', -17 if small else -13, offset=.08, pitch=k); c(e, 'sparkle-02' if sty == 'gpill' else 'pop-02', -19 if small else -16, offset=.08)
    elif sty in ('red', 'gold'):  # accent word
        c(e, 'impact-04', -14, offset=.08, pitch=k); c(e, 'pop-01', -20, offset=.08)
    else:  # regular word: soft swish + click
        c(e, 'whoosh-03', -20 if sz >= 90 else -22, 'end', offset=.08, dur=.25); c(e, 'ui-click-05', -17 if sz >= 90 else -19, offset=.08, pitch=k)
json.dump(C, open('sounds/cues.json', 'w'), indent=0); print(len(C), 'cues')
