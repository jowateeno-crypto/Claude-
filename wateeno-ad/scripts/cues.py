# Writes sounds/cues.json: every sound effect is tied to a named event from ad.html (window.EVENTS).
import json
C = []
def c(ev, f, db, al='peak', **k): d = {'event': ev, 'file': f, 'db': db, 'align': al}; d.update(k); C.append(d)
# 0 hook: one hit per word, then the line lands
c('hookOut', 'whoosh-01', -20)
# 1 logo
c('hit', 'riser-06', -10); c('hit', 'sub-boom-04', -5); c('hit', 'impact-02', -7)
c('line', 'sparkle-01', -26, 'start', dur=1.8); c('iconIn', 'sparkle-03', -20)
c('wordmark', 'whoosh-02', -22); c('wordmark', 'sparkle-05', -22)
c('morphEnd', 'whoosh-01', -13); c('morph', 'whoosh-05', -24, 'start')
# 2 social
c('explore', 'slide-04', -20); c('clip', 'whoosh-03', -14); c('clipOut', 'whoosh-06', -15)
c('search', 'slide-05', -20); c('searchTap', 'ui-click-02', -12)
for i in range(5): c('rows', 'pop-02', -22, offset=i * .16, pitch=1 + i * .05)
c('fan', 'whoosh-05', -18)
c('liveReveal', 'riser-02', -15, 'end'); c('liveReveal', 'whoosh-01', -11); c('liveReveal', 'sub-boom-05', -12)
# 3 live
c('tap', 'ui-click-02', -12); c('room', 'slide-05', -17);
c('roomSwipe', 'whoosh-03', -18); c('pad', 'notification-06', -19); c('padTap', 'ui-click-06', -11); c('games', 'whoosh-06', -12, offset=-.05)
# 4 games
c('games', 'impact-02', -5); c('games', 'sub-boom-04', -7)
c('game1', 'whoosh-03', -16); c('game2', 'impact-04', -13, pitch=.9); c('game3', 'whoosh-02', -16); c('game4', 'whoosh-05', -15)
c('game5', 'glitch-02', -17, dur=.5); c('game6', 'whoosh-06', -15, pitch=.85)
c('dieRoll', 'ui-click-03', -15); c('dieRoll', 'ui-click-03', -17, offset=.25, pitch=1.15); c('dieRoll', 'ui-click-03', -18, offset=.5, pitch=.9); c('dieLand', 'tick-05', -11)
c('cardLift', 'paper-03', -12); c('cardLand', 'paper-04', -14)
c('striker', 'ui-click-05', -10); c('coinHit', 'pop-04', -11); c('chess1', 'ui-click-01', -10); c('chess2', 'ui-click-01', -11, pitch=.9); c('chess3', 'ui-click-01', -10, pitch=1.05); c('chess4', 'ui-click-01', -9, pitch=.85); c('chess4', 'pop-04', -14)
shut = ['shutter-01', 'shutter-02', 'shutter-03', 'shutter-04', 'shutter-05', 'shutter-06', 'shutter-02', 'shutter-01']
for i in range(8): c(f'flash{i}', shut[i], -17, 'start', dur=.2, pitch=1 + i * .03)
# leaderboard
c('lb', 'impact-02', -6); c('lb', 'sub-boom-05', -10); c('lb', 'pop-03', -14);
# 5 community
c('flipMid', 'whoosh-06', -14); c('chats', 'notification-04', -19); c('plane', 'slide-04', -18); c('groups', 'notification-01', -21)
c('theme', 'slide-05', -20); c('themeWipe', 'whoosh-02', -18); c('soon', 'riser-03', -15, 'end')
# 6 coming soon
c('soon', 'sub-boom-01', -13, 'start')
C.append({'type': 'bed', 'file': 'tick-03', 'event': 'soon', 'to_event': 'soonHit', 'db': -24, 'fade_in': 1.0, 'fade_out': .3})
c('panel', 'whoosh-01', -18)
for i in range(6): c(f'svc{i}', 'notification-06', -20, pitch=1 + .04 * i); c(f'svc{i}', 'pop-04', -22)
c('panelOut', 'whoosh-02', -20)
c('soonHit', 'riser-01', -12, 'end'); c('soonHit', 'impact-02', -4); c('soonHit', 'sub-boom-04', -5)
c('brand', 'whoosh-01', -12)
# 7 brand
c('appTap', 'ui-click-02', -10); c('appOpen', 'whoosh-05', -16); c('appLand', 'impact-02', -8); c('appLand', 'sparkle-05', -15)
c('wm2', 'whoosh-03', -20); c('cta', 'impact-04', -12); c('cta', 'sparkle-02', -15)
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
# game-name chips and LIVE badge
for i in range(7): c(f'chip{i}', 'pop-02', -18, pitch=1 + i * .03)
c('liveBadge', 'notification-06', -19)
json.dump(C, open('sounds/cues.json', 'w'), indent=0); print(len(C), 'cues')
