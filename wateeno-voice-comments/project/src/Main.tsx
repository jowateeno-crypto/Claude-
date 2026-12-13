import React, {useEffect, useState} from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  continueRender,
  delayRender,
  interpolate,
  random,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  Easing,
} from 'remotion';
import * as I from './icons';

const FONT = `'Tajawal', sans-serif`;
const AE: React.FC<{c: string; size?: number}> = ({c, size = 34}) => (
  <Img src={staticFile(`ae/${c}.png`)} style={{width: size, height: size, verticalAlign: 'middle', display: 'inline-block'}} />
);
const RED = '#ff1f3d';
const YEL = '#F7C531';
const ORA = '#F28C28';
const BLUE = '#1f6fe5';

// ---------- timeline (frames @30fps) ----------
const T = {
  phoneIn: 52,
  tapComments: 98,
  sheetUp: 104,
  listIn: 118,
  tapMic: 170,
  recStart: 174,
  tapStop: 242,
  voiceIn: 250,
  tapMusic: 302,
  trimUp: 308,
  trimAnim: 328,
  designUp: 360,
  selectIris: 378,
  designDown: 394,
  tapDone: 406,
  trimDown: 410,
  musicIn: 420,
  longPress: 452,
  reactIn: 468,
  tapHeart: 505,
  reactOut: 520,
  outro: 528,
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const lin = (f: number, a: number[], b: number[], ease?: (t: number) => number) =>
  interpolate(f, a, b, {...clamp, easing: ease});
const EO = Easing.bezier(0.22, 1, 0.36, 1);
const EIO = Easing.bezier(0.65, 0, 0.35, 1);

const useSpring = (start: number, damping = 16, mass = 0.7) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - start, fps, config: {damping, mass, stiffness: 140}});
};

// ---------- fonts ----------
const useFonts = () => {
  const [h] = useState(() => delayRender('fonts'));
  useEffect(() => {
    const faces: Promise<unknown>[] = [];
    for (const w of [500, 700, 800]) {
      for (const sub of ['arabic', 'latin']) {
        const ff = new FontFace('Tajawal', `url(${staticFile(`fonts/tajawal-${sub}-${w}-normal.woff2`)})`, {
          weight: String(w),
          unicodeRange: sub === 'arabic' ? 'U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200F' : 'U+0000-00FF, U+2000-206F',
        });
        document.fonts.add(ff);
        faces.push(ff.load());
      }
    }
    Promise.all(faces)
      .then(() => continueRender(h))
      .catch((e) => {
        console.error(e);
        continueRender(h);
      });
  }, [h]);
};

// ---------- small UI pieces ----------
const Bars: React.FC<{n: number; seed: string; h: number; w: number; gap: number; color: string; activeColor?: string; progress?: number; live?: number}> = ({
  n,
  seed,
  h,
  w,
  gap,
  color,
  activeColor,
  progress = 0,
  live,
}) => {
  const f = useCurrentFrame();
  return (
    <div style={{display: 'flex', alignItems: 'center', gap, height: h}}>
      {new Array(n).fill(0).map((_, i) => {
        let v = 0.25 + 0.75 * Math.abs(Math.sin(i * 0.9 + random(seed + i) * 3)) * (0.5 + random(seed + 'b' + i) * 0.5);
        if (live !== undefined) {
          v = 0.2 + 0.8 * Math.abs(Math.sin(f * 0.35 + i * 1.3 + random(seed + i) * 6)) * random(seed + 'c' + Math.floor(f / 3) + i);
        }
        const on = i / n < progress;
        return <div key={i} style={{width: w, height: Math.max(4, v * h), borderRadius: w, background: on && activeColor ? activeColor : color}} />;
      })}
    </div>
  );
};

const Avatar: React.FC<{c1: string; c2: string; letter?: string; size?: number; img?: string}> = ({c1, c2, letter, size = 62, img}) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size,
      background: `linear-gradient(135deg, ${c1}, ${c2})`,
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      color: '#fff',
      fontWeight: 800,
      fontSize: size * 0.42,
      flexShrink: 0,
      overflow: 'hidden',
      border: '2px solid #fff',
      boxShadow: '0 2px 6px rgba(0,0,0,.15)',
    }}
  >
    {img ? <Img src={staticFile(img)} style={{width: '120%', height: '120%', objectFit: 'contain', background: '#000'}} /> : letter}
  </div>
);

// Iris music card (dark)
const IrisCard: React.FC<{width: number; time: string; progress?: number; playing?: boolean}> = ({width, time, progress = 0, playing}) => {
  const f = useCurrentFrame();
  const h = width * 0.215;
  return (
    <div
      style={{
        width,
        height: h,
        borderRadius: h,
        background: 'linear-gradient(180deg,#1b130d,#0c0806)',
        border: '2px solid #6b4a2c',
        display: 'flex',
        alignItems: 'center',
        padding: `0 ${h * 0.08}px 0 ${h * 0.18}px`,
        gap: h * 0.18,
        direction: 'ltr',
        boxShadow: '0 8px 24px rgba(60,30,10,.35)',
      }}
    >
      <div style={{background: '#2e2017', color: '#d6a46c', borderRadius: 40, padding: `${h * 0.07}px ${h * 0.16}px`, fontSize: h * 0.2, fontWeight: 700}}>1x</div>
      <div style={{color: '#f3e6d8', fontSize: h * 0.21, fontWeight: 500, width: h * 0.55}}>{time}</div>
      <div style={{position: 'relative', flex: 1}}>
        <Bars n={34} seed="iris" h={h * 0.55} w={Math.max(3, h * 0.035)} gap={h * 0.035} color="#6e4a2e" activeColor="#e8a86a" progress={progress} />
        <div
          style={{
            position: 'absolute',
            top: '50%',
            left: `${progress * 100}%`,
            width: h * 0.15,
            height: h * 0.15,
            marginTop: -h * 0.075,
            marginLeft: -h * 0.075,
            borderRadius: 99,
            background: '#e8a86a',
            border: '2px solid #1b130d',
          }}
        />
      </div>
      <I.Note size={h * 0.3} color="#d6a46c" />
      <div style={{position: 'relative', width: h * 0.86, height: h * 0.86, flexShrink: 0}}>
        <Img
          src={staticFile('eye.png')}
          style={{width: '100%', height: '100%', borderRadius: 999, border: '2px solid #8a5a33', transform: `rotate(${playing ? f * 2 : 0}deg)`}}
        />
        <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          {playing ? <I.Pause size={h * 0.34} color="#fff" /> : <I.Play size={h * 0.34} color="#fff" />}
        </div>
      </div>
    </div>
  );
};

// generic small "bubble"/"wave" card used by design chooser
const LightCard: React.FC<{width: number; bg: string; tail?: boolean}> = ({width, bg, tail}) => {
  const h = width * 0.19;
  return (
    <div style={{position: 'relative', width, height: h, borderRadius: h, background: bg, display: 'flex', alignItems: 'center', padding: `0 ${h * 0.1}px 0 ${h * 0.2}px`, gap: h * 0.18, direction: 'ltr'}}>
      <div style={{background: '#d5d8dd', color: '#333', borderRadius: 12, padding: `${h * 0.05}px ${h * 0.14}px`, fontSize: h * 0.24, fontWeight: 700}}>1x</div>
      <div style={{color: '#666', fontSize: h * 0.24}}>0:30</div>
      <div style={{flex: 1}}>
        <Bars n={30} seed="lc" h={h * 0.55} w={3} gap={4} color="#f6df9a" />
      </div>
      <div style={{width: h * 0.75, height: h * 0.75, borderRadius: 99, background: YEL, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <I.Play size={h * 0.32} color="#111" />
      </div>
      {tail && <div style={{position: 'absolute', right: -6, bottom: -4, width: 30, height: 22, background: bg, transform: 'skewX(-35deg)', borderRadius: 4}} />}
    </div>
  );
};

// Voice comment card (blue)
const VoiceCard: React.FC<{width: number}> = ({width}) => {
  const h = width * 0.18;
  return (
    <div style={{width, height: h, borderRadius: h, background: '#eef1f5', display: 'flex', alignItems: 'center', padding: `0 ${h * 0.1}px 0 ${h * 0.2}px`, gap: h * 0.18, direction: 'ltr'}}>
      <div style={{background: '#d5d8dd', color: '#333', borderRadius: 12, padding: `${h * 0.05}px ${h * 0.14}px`, fontSize: h * 0.24, fontWeight: 700}}>1x</div>
      <div style={{color: '#555', fontSize: h * 0.24, fontWeight: 500}}>0:08</div>
      <div style={{flex: 1}}>
        <Bars n={30} seed="voice" h={h * 0.55} w={3} gap={4} color="#b7bdc6" />
      </div>
      <div style={{position: 'relative', width: h * 0.78, height: h * 0.78, borderRadius: 99, background: BLUE, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <I.Play size={h * 0.32} color="#fff" />
        <div style={{position: 'absolute', left: -2, bottom: -4, width: h * 0.3, height: h * 0.3, borderRadius: 99, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
          <I.Mic size={h * 0.2} color={BLUE} />
        </div>
      </div>
    </div>
  );
};

// ---------- tap indicator ----------
const Tap: React.FC<{at: number; x: number; y: number; long?: number}> = ({at, x, y, long = 0}) => {
  const f = useCurrentFrame();
  const appear = lin(f, [at - 12, at - 4], [0, 1], EO);
  const leave = lin(f, [at + long + 6, at + long + 14], [1, 0]);
  const op = Math.min(appear, leave);
  if (op <= 0) return null;
  const press = f < at ? lin(f, [at - 4, at], [1, 0.8]) : f < at + long ? 0.8 : lin(f, [at + long, at + long + 6], [0.8, 1]);
  const ripple = lin(f, [at, at + 16], [0, 1], EO);
  const lp = long ? lin(f, [at, at + long], [0, 1]) : 0;
  return (
    <div style={{position: 'absolute', left: x, top: y, width: 0, height: 0, zIndex: 50, opacity: op}}>
      {f >= at && (
        <div
          style={{
            position: 'absolute',
            left: -70 * (0.4 + ripple),
            top: -70 * (0.4 + ripple),
            width: 140 * (0.4 + ripple),
            height: 140 * (0.4 + ripple),
            borderRadius: 999,
            border: `5px solid ${RED}`,
            opacity: 1 - ripple,
          }}
        />
      )}
      {long > 0 && f >= at && (
        <svg width={120} height={120} style={{position: 'absolute', left: -60, top: -60, transform: 'rotate(-90deg)'}}>
          <circle cx={60} cy={60} r={52} stroke={RED} strokeWidth={7} fill="none" strokeDasharray={`${2 * Math.PI * 52 * lp} 999`} strokeLinecap="round" />
        </svg>
      )}
      <div
        style={{
          position: 'absolute',
          left: -38,
          top: -38,
          width: 76,
          height: 76,
          borderRadius: 99,
          background: 'rgba(255,255,255,.55)',
          border: '4px solid rgba(255,255,255,.95)',
          boxShadow: '0 6px 20px rgba(0,0,0,.35), inset 0 0 0 3px rgba(255,31,61,.55)',
          transform: `scale(${press})`,
        }}
      />
    </div>
  );
};

// ---------- feed (behind the comments sheet) ----------
const Feed: React.FC = () => (
  <div style={{position: 'absolute', inset: 0, background: '#f3f4f6'}}>
    <div style={{height: 54, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 34px', fontSize: 22, fontWeight: 700, color: '#111', direction: 'ltr'}}>
      <span>3:52</span>
      <span style={{display: 'flex', gap: 6}}>
        <span style={{width: 30, height: 14, borderRadius: 4, border: '2px solid #111'}} />
      </span>
    </div>
    <div style={{margin: '6px 8px', background: '#fff', borderRadius: 34, border: '2px solid #222', overflow: 'hidden'}}>
      <div style={{display: 'flex', alignItems: 'center', padding: '18px 22px', direction: 'ltr', gap: 14}}>
        <Avatar c1="#000" c2="#000" img="logo.png" size={64} />
        <div style={{flex: 1}}>
          <div style={{fontSize: 28, fontWeight: 800, color: '#222', display: 'flex', alignItems: 'center', gap: 6}}>
            wateeno <I.Verified size={22} color="#9aa3ad" />
          </div>
          <div style={{fontSize: 20, color: '#7b8591', display: 'flex', alignItems: 'center', gap: 6}}>
            Sep 14 · <I.Globe size={18} color="#7b8591" />
          </div>
        </div>
        <div style={{border: '2px solid #c9ced6', borderRadius: 40, padding: '8px 22px', fontSize: 22, fontWeight: 700, display: 'flex', alignItems: 'center', gap: 8}}>
          <I.Check size={18} color="#22a35a" stroke={3} /> تتابعه
        </div>
        <I.Dots size={30} color="#555" />
      </div>
      <Img src={staticFile('calligraphy.jpg')} style={{width: '100%', display: 'block'}} />
      <div style={{display: 'flex', justifyContent: 'space-around', alignItems: 'center', padding: '20px 10px', direction: 'ltr', fontSize: 24, fontWeight: 700, color: '#222'}}>
        <span style={{display: 'flex', alignItems: 'center', gap: 8}}>
          <I.Heart size={38} color="#111" /> 349
        </span>
        <span style={{display: 'flex', alignItems: 'center', gap: 8}}>
          <I.Comment size={38} color="#111" /> 43
        </span>
        <span style={{display: 'flex', alignItems: 'center', gap: 8}}>
          <I.Repost size={36} color="#111" /> 45
        </span>
        <span style={{display: 'flex', alignItems: 'center', gap: 8}}>
          <I.Send size={36} color="#111" /> 6
        </span>
      </div>
    </div>
    <div style={{margin: '14px 8px', background: '#fff', borderRadius: 34, border: '2px solid #222', overflow: 'hidden', height: 700}}>
      <div style={{display: 'flex', alignItems: 'center', padding: '18px 22px', direction: 'ltr', gap: 14}}>
        <Avatar c1="#000" c2="#000" img="logo.png" size={64} />
        <div style={{fontSize: 28, fontWeight: 800, color: '#222'}}>wateeno</div>
      </div>
      <div style={{height: 600, background: 'radial-gradient(circle at 50% 40%, #3a0b12, #0b0b0d 70%)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
        <Img src={staticFile('logo.png')} style={{width: 300}} />
      </div>
    </div>
  </div>
);

// ---------- comments ----------
type Item = {key: string; h: number; start?: number; node: React.ReactNode};

const CommentRow: React.FC<{name: string; time: string; avatar: React.ReactNode; you?: boolean; likes?: number; children: React.ReactNode; badge?: boolean}> = ({
  name,
  time,
  avatar,
  you,
  likes,
  children,
  badge,
}) => (
  <div style={{display: 'flex', gap: 18, padding: '18px 26px 14px', direction: 'rtl', borderBottom: '2px solid #eef0f2'}}>
    {avatar}
    <div style={{flex: 1}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 10}}>
        <span style={{fontSize: 27, fontWeight: 800, color: '#1d1d1f', direction: 'ltr'}}>{name}</span>
        {badge && <I.Verified size={22} color={BLUE} />}
        {you && <span style={{background: '#e4f0ff', color: BLUE, borderRadius: 20, padding: '2px 14px', fontSize: 20, fontWeight: 700}}>أنت</span>}
        <span style={{marginRight: 'auto', fontSize: 20, color: '#8a939e'}}>{time}</span>
      </div>
      <div style={{marginTop: 8}}>{children}</div>
      <div style={{display: 'flex', alignItems: 'center', gap: 16, marginTop: 10}}>
        {likes !== undefined && (
          <span style={{display: 'flex', alignItems: 'center', gap: 6, color: '#6b7280', fontSize: 22}}>
            <I.Heart size={28} color="#6b7280" /> {likes}
          </span>
        )}
        <span style={{background: '#eceef1', borderRadius: 30, padding: '4px 22px', fontSize: 20, color: '#444'}}>رد</span>
        <span style={{marginRight: 'auto', background: '#eceef1', borderRadius: 30, padding: '0 18px', height: 34, display: 'flex', alignItems: 'center'}}>
          <I.Dots size={24} color="#666" />
        </span>
      </div>
    </div>
  </div>
);

const MY_AV = <Avatar c1="#ff3b5c" c2="#7a0b1c" letter="M" />;

const CommentList: React.FC<{reactionBadge: number}> = ({reactionBadge}) => {
  const f = useCurrentFrame();
  const items: Item[] = [
    {
      key: 'music',
      h: 230,
      start: T.musicIn,
      node: (
        <CommentRow name="m1p" time="الآن" you avatar={MY_AV}>
          <div style={{position: 'relative', display: 'inline-block'}}>
            <IrisCard width={520} time="0:09" />
            {reactionBadge > 0 && (
              <div
                style={{
                  position: 'absolute',
                  right: 30,
                  bottom: -26,
                  background: '#fff',
                  borderRadius: 30,
                  padding: '2px 10px 2px 6px',
                  boxShadow: '0 3px 10px rgba(0,0,0,.2)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 2,
                  transform: `scale(${reactionBadge})`,
                  fontSize: 20,
                  fontWeight: 800,
                  direction: 'ltr',
                }}
              >
                <Img src={staticFile('emo6.png')} style={{width: 38, height: 38}} /> 1
              </div>
            )}
          </div>
        </CommentRow>
      ),
    },
    {
      key: 'voice',
      h: 210,
      start: T.voiceIn,
      node: (
        <CommentRow name="m1p" time="الآن" you avatar={MY_AV}>
          <VoiceCard width={520} />
        </CommentRow>
      ),
    },
    {
      key: 'ta',
      h: 160,
      node: (
        <CommentRow name="t.a" time="2 شهر" likes={9} avatar={<Avatar c1="#c79b52" c2="#3a2a14" letter="T" />}>
          <span style={{display: 'flex', gap: 4}}><AE c="2764-fe0f-200d-1f525" /><AE c="2728" /></span>
        </CommentRow>
      ),
    },
    {
      key: 'gggc',
      h: 160,
      node: (
        <CommentRow name="gggc" badge time="2 شهر" likes={9} avatar={<Avatar c1="#5fb3e8" c2="#2a5a3a" letter="G" />}>
          <span style={{fontSize: 28, fontWeight: 500, color: '#222'}}>احلا تطبيق</span>
        </CommentRow>
      ),
    },
    {
      key: '012',
      h: 160,
      node: (
        <CommentRow name="012" time="2 شهر" likes={3} avatar={<Avatar c1="#333" c2="#000" letter="0" />}>
          <span style={{fontSize: 28, fontWeight: 500, color: '#222'}}>فخامة <AE c="1f525" size={30} /></span>
        </CommentRow>
      ),
    },
    {
      key: 'av',
      h: 160,
      node: (
        <CommentRow name="a.v" time="2 شهر" likes={2} avatar={<Avatar c1="#555" c2="#111" letter="A" />}>
          <span style={{fontSize: 28, fontWeight: 500, color: '#222'}}>الي يتابعني ارد له المتابعة <AE c="2764-fe0f" size={28} /></span>
        </CommentRow>
      ),
    },
  ];
  let idx = 0;
  return (
    <div>
      {items.map((it) => {
        let hp = 1;
        let op = 1;
        let tx = 0;
        let flash = 0;
        if (it.start !== undefined) {
          hp = lin(f, [it.start, it.start + 12], [0, 1], EO);
          op = lin(f, [it.start + 4, it.start + 14], [0, 1]);
          tx = lin(f, [it.start + 4, it.start + 16], [60, 0], EO);
          flash = lin(f, [it.start + 10, it.start + 20, it.start + 45], [0, 1, 0]);
        } else {
          const s = T.listIn + idx * 5;
          idx++;
          op = lin(f, [s, s + 10], [0, 1]);
          tx = lin(f, [s, s + 14], [40, 0], EO);
        }
        if (hp <= 0) return null;
        return (
          <div key={it.key} style={{height: it.h * hp, overflow: 'visible', position: 'relative'}}>
            <div style={{opacity: op, transform: `translateY(${tx}px)`, background: `rgba(255,222,120,${flash * 0.35})`}}>{it.node}</div>
          </div>
        );
      })}
    </div>
  );
};

const QUICK = ['1f602', '1f62e', '1f60d', '1f622', '1f44f', '1f525', '1f64c', '2764-fe0f'];

const InputArea: React.FC = () => {
  const f = useCurrentFrame();
  const recording = f >= T.recStart && f < T.tapStop + 4;
  const secs = Math.min(8, Math.floor(lin(f, [T.recStart, T.tapStop - 4], [0, 8.99])));
  const musicPulse = f > T.tapMusic - 40 && f < T.tapMusic + 4 ? 1 + 0.08 * Math.sin((f - T.tapMusic) * 0.6) : 1;
  const micPulse = f > T.tapMic - 30 && f < T.tapMic + 2 ? 1 + 0.12 * Math.sin((f - T.tapMic) * 0.6) : 1;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 250, background: '#fff', borderTop: '2px solid #eef0f2'}}>
      <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '18px 20px 10px', direction: 'ltr'}}>
        <div
          style={{
            position: 'relative',
            width: 64,
            height: 64,
            borderRadius: 99,
            background: '#eef0f3',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `scale(${musicPulse})`,
            boxShadow: musicPulse > 1 ? `0 0 0 ${6 * (musicPulse - 1) * 12}px rgba(247,197,49,.35)` : 'none',
          }}
        >
          <I.Note size={34} color="#111" />
          <div style={{position: 'absolute', left: -2, bottom: -2, width: 26, height: 26, borderRadius: 99, background: '#111', color: '#fff', fontSize: 22, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', lineHeight: 1}}>
            +
          </div>
        </div>
        {QUICK.map((e) => (
          <AE key={e} c={e} size={52} />
        ))}
      </div>
      <div style={{display: 'flex', alignItems: 'center', gap: 14, padding: '10px 20px', direction: 'ltr'}}>
        {recording ? (
          <>
            <div style={{width: 74, height: 74, borderRadius: 99, background: '#eef0f3', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <I.Trash size={34} color="#444" />
            </div>
            <div style={{flex: 1, height: 82, borderRadius: 50, background: '#eef1f5', display: 'flex', alignItems: 'center', padding: '0 26px', gap: 14}}>
              <div style={{width: 18, height: 18, borderRadius: 99, background: '#e02424', opacity: 0.5 + 0.5 * Math.abs(Math.sin(f * 0.2))}} />
              <span style={{fontSize: 30, fontWeight: 800, color: '#111', width: 66}}>0:0{secs}</span>
              <div style={{flex: 1, overflow: 'hidden'}}>
                <Bars n={26} seed="rec" h={40} w={4} gap={5} color="#9aa5b4" live={1} />
              </div>
              <span style={{fontSize: 22, color: '#7b8591', direction: 'rtl'}}>حتى 30 ثانية</span>
            </div>
            <div style={{width: 82, height: 82, borderRadius: 99, background: BLUE, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: `0 0 0 ${8 + 6 * Math.sin(f * 0.25)}px rgba(31,111,229,.18)`}}>
              <div style={{width: 24, height: 24, borderRadius: 5, background: '#fff'}} />
            </div>
          </>
        ) : (
          <>
            <div style={{flex: 1, height: 82, borderRadius: 50, background: '#eef1f5', display: 'flex', alignItems: 'center', justifyContent: 'flex-end', padding: '0 26px', gap: 20}}>
              <span style={{fontSize: 27, color: '#8a939e', direction: 'rtl'}}>اكتب تعليقاً...</span>
              <I.Smile size={36} color="#555" />
              <div style={{transform: `scale(${micPulse})`}}>
                <I.Mic size={36} color="#555" />
              </div>
            </div>
            <div style={{width: 82, height: 82, borderRadius: 99, background: '#eef1f5', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <I.SendFilled size={38} color="#33405a" />
            </div>
          </>
        )}
      </div>
    </div>
  );
};

const SHEET_TOP = 300;

const CommentsSheet: React.FC<{reactionBadge: number}> = ({reactionBadge}) => {
  const f = useCurrentFrame();
  const up = useSpring(T.sheetUp, 18, 0.8);
  const y = interpolate(up, [0, 1], [1300, SHEET_TOP]);
  if (f < T.sheetUp) return null;
  const count = f >= T.musicIn + 8 ? 45 : f >= T.voiceIn + 8 ? 44 : 43;
  const bump = Math.max(lin(f, [T.voiceIn + 8, T.voiceIn + 14, T.voiceIn + 22], [1, 1.3, 1]), lin(f, [T.musicIn + 8, T.musicIn + 14, T.musicIn + 22], [1, 1.3, 1]));
  const headerOp = lin(f, [T.sheetUp + 8, T.sheetUp + 16], [0, 1]);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: `rgba(0,0,0,${0.35 * up})`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 1520 - SHEET_TOP, background: '#fff', borderRadius: '44px 44px 0 0', overflow: 'hidden', boxShadow: '0 -10px 40px rgba(0,0,0,.25)'}}>
        <div style={{width: 90, height: 8, borderRadius: 9, background: '#c8cdd4', margin: '16px auto 0'}} />
        <div style={{opacity: headerOp, display: 'flex', alignItems: 'center', padding: '18px 30px 20px', direction: 'ltr', borderBottom: '2px solid #eef0f2', gap: 34}}>
          <I.Close size={36} color="#111" stroke={2.4} />
          <I.Expand size={34} color="#111" stroke={2.4} />
          <I.Sort size={34} color="#111" stroke={2.4} />
          <div style={{marginLeft: 'auto', fontSize: 34, fontWeight: 800, direction: 'rtl', color: '#111'}}>
            التعليقات <span style={{display: 'inline-block', transform: `scale(${bump})`, color: bump > 1.01 ? RED : '#111'}}>{count}</span>
          </div>
        </div>
        <div style={{opacity: headerOp, display: 'flex', alignItems: 'center', gap: 16, padding: '18px 26px', direction: 'rtl'}}>
          <Avatar c1="#000" c2="#000" img="logo.png" size={66} />
          <div>
            <div style={{fontSize: 30, fontWeight: 800, color: '#111', direction: 'ltr', display: 'flex', alignItems: 'center', gap: 8}}>
              wateeno <I.Verified size={22} color="#9aa3ad" />
            </div>
            <div style={{fontSize: 22, color: '#7b8591'}}>1.3K مشاهدة</div>
          </div>
        </div>
        <div style={{position: 'absolute', top: 230, left: 0, right: 0, bottom: 250, overflow: 'hidden'}}>
          <CommentList reactionBadge={reactionBadge} />
        </div>
        <div style={{opacity: lin(f, [T.sheetUp + 10, T.sheetUp + 20], [0, 1])}}>
          <InputArea />
        </div>
      </div>
    </>
  );
};

// ---------- trim sheet + design chooser ----------
const TRIM_TOP = 260;
const TrimSheet: React.FC = () => {
  const f = useCurrentFrame();
  const inS = useSpring(T.trimUp, 18, 0.8);
  const designIn = useSpring(T.designUp, 18, 0.8);
  const out = lin(f, [T.trimDown, T.trimDown + 10], [0, 1], EIO);
  if (f < T.trimUp || out >= 1) return null;
  const y = interpolate(inS, [0, 1], [1400, TRIM_TOP]) + out * 1400;
  const handleL = lin(f, [T.trimAnim, T.trimAnim + 22], [0, 46], EIO);
  const handleR = lin(f, [T.trimAnim + 6, T.trimAnim + 28], [0, 30], EIO);
  const prog = lin(f, [T.trimUp + 10, T.trimDown], [0.02, 0.85]);
  const playing = f > T.trimUp + 10;
  const sec = Math.min(9, Math.floor(prog * 10));
  const designOut = lin(f, [T.designDown, T.designDown + 10], [0, 1], EIO);
  const dy = f < T.designUp ? 2000 : interpolate(designIn, [0, 1], [900, 0]) + designOut * 900;
  const sel = f >= T.selectIris ? 1 : 0;
  const selPop = lin(f, [T.selectIris, T.selectIris + 6, T.selectIris + 12], [1, 1.25, 1]);
  return (
    <>
      <div style={{position: 'absolute', inset: 0, background: `rgba(0,0,0,${0.4 * inS * (1 - out)})`}} />
      <div style={{position: 'absolute', left: 0, right: 0, top: y, height: 1520 - TRIM_TOP, background: '#fff', borderRadius: '44px 44px 0 0', overflow: 'hidden', direction: 'rtl'}}>
        <div style={{width: 80, height: 7, borderRadius: 9, background: '#444', margin: '18px auto 0'}} />
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '26px 44px 10px', fontSize: 30}}>
          <span style={{color: YEL, fontWeight: 700}}>إلغاء</span>
          <span style={{fontWeight: 800, color: '#111', fontSize: 34}}>قص</span>
          <span style={{color: YEL, fontWeight: 700}}>تعديل</span>
        </div>
        <div style={{display: 'flex', justifyContent: 'center', marginTop: 34}}>
          <IrisCard width={630} time={`0:0${sec}`} progress={prog} playing={playing} />
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 12, padding: '30px 44px 0', color: YEL, fontSize: 26, fontWeight: 700}}>
          <span>أداة القص البسيطة</span>
          <I.Sliders size={30} color={YEL} />
        </div>
        <div style={{margin: '22px 30px 0', background: '#f2f2f2', borderRadius: 34, padding: '26px 26px 30px'}}>
          <div style={{textAlign: 'center', fontSize: 28, color: '#64748b', fontWeight: 700, direction: 'ltr'}}>
            9s · 0:00 – 0:09 <span style={{color: YEL}}>0:0{sec}</span>
          </div>
          <div style={{fontSize: 22, color: '#555', marginTop: 22}}>المقطع الكامل · اضغط أو اسحب للانتقال</div>
          <div style={{marginTop: 10, border: `3px solid #c58b2a`, borderRadius: 14, background: '#dcdcdc', padding: '10px 8px', direction: 'ltr'}}>
            <Bars n={44} seed="full" h={60} w={7} gap={6} color={YEL} activeColor={ORA} progress={prog} />
          </div>
          <div style={{fontSize: 22, color: '#555', marginTop: 24}}>تعديل الجزء المحدد</div>
          <div style={{position: 'relative', marginTop: 10, height: 130, borderRadius: 10, background: '#dcdcdc', overflow: 'hidden', direction: 'ltr', display: 'flex', alignItems: 'center', padding: '0 34px'}}>
            <Bars n={40} seed="sel" h={100} w={8} gap={6} color="#fbb92a" activeColor={ORA} progress={prog} />
            <div style={{position: 'absolute', top: 0, bottom: 0, left: 0, width: handleL, background: 'rgba(0,0,0,.25)'}} />
            <div style={{position: 'absolute', top: 0, bottom: 0, right: 0, width: handleR, background: 'rgba(0,0,0,.25)'}} />
            <div style={{position: 'absolute', top: 0, bottom: 0, left: handleL, width: 30, background: `linear-gradient(${ORA},${YEL})`, borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{width: 5, height: 40, background: '#fff', borderRadius: 3}} />
            </div>
            <div style={{position: 'absolute', top: 0, bottom: 0, right: handleR, width: 30, background: `linear-gradient(${ORA},${YEL})`, borderRadius: 8, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <div style={{width: 5, height: 40, background: '#fff', borderRadius: 3}} />
            </div>
            <div style={{position: 'absolute', top: 0, bottom: 0, left: `${8 + prog * 84}%`, width: 4, background: '#fff', boxShadow: '0 0 4px rgba(0,0,0,.4)'}} />
          </div>
        </div>
        <div style={{textAlign: 'center', fontSize: 26, color: '#444', marginTop: 26}}>حدّد ما يصل إلى 30 ث للإرسال.</div>
        <div
          style={{
            margin: '22px 40px 0',
            height: 92,
            borderRadius: 60,
            background: YEL,
            color: '#fff',
            fontSize: 34,
            fontWeight: 800,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            transform: `scale(${lin(f, [T.tapDone - 3, T.tapDone, T.tapDone + 5], [1, 0.94, 1])})`,
          }}
        >
          تم
        </div>
        {/* design chooser */}
        <div style={{position: 'absolute', inset: 0, background: `rgba(0,0,0,${f >= T.designUp ? 0.35 * designIn * (1 - designOut) : 0})`}} />
        <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 760, transform: `translateY(${dy}px)`, background: '#fff', borderRadius: '44px 44px 0 0', padding: '34px 34px', boxShadow: '0 -10px 30px rgba(0,0,0,.15)'}}>
          <div style={{fontSize: 38, fontWeight: 800, color: '#111'}}>تصميم البطاقة</div>
          {[
            {name: 'آيرس', node: <IrisCard width={560} time="0:30" />},
            {name: 'فقاعة', node: <LightCard width={560} bg="#e8f6fd" tail />},
            {name: 'موجة صوتية', node: <LightCard width={560} bg="#efefef" />},
          ].map((o, i) => (
            <div key={o.name} style={{marginTop: 26}}>
              <div style={{fontSize: 26, color: '#222', fontWeight: 700}}>{o.name}</div>
              <div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: 12}}>
                <div style={{transform: i === 0 && sel ? `scale(${1 + (selPop - 1) * 0.15})` : undefined}}>{o.node}</div>
                <div
                  style={{
                    width: 42,
                    height: 42,
                    borderRadius: 99,
                    border: `4px solid ${i === 0 && sel ? YEL : '#64748b'}`,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    transform: i === 0 ? `scale(${selPop})` : undefined,
                  }}
                >
                  {i === 0 && sel ? <div style={{width: 22, height: 22, borderRadius: 99, background: YEL}} /> : null}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </>
  );
};

// ---------- reaction overlay ----------
const REACT_Y = 470;
const ReactionOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inP = lin(f, [T.reactIn - 6, T.reactIn + 6], [0, 1], EO);
  const outP = lin(f, [T.reactOut, T.reactOut + 8], [0, 1], EIO);
  if (f < T.reactIn - 6 || outP >= 1) return null;
  const op = inP * (1 - outP);
  const cardS = spring({frame: f - T.reactIn + 4, fps, config: {damping: 14, stiffness: 160}});
  const heartFly = lin(f, [T.tapHeart, T.tapHeart + 14], [0, 1], EIO);
  return (
    <div style={{position: 'absolute', inset: 0, opacity: op, zIndex: 40}}>
      <div style={{position: 'absolute', inset: 0, backdropFilter: 'blur(14px)', background: 'rgba(235,235,238,.55)'}} />
      {/* emoji bar */}
      <div
        style={{
          position: 'absolute',
          left: 34,
          right: 34,
          top: REACT_Y,
          height: 136,
          background: '#fff',
          borderRadius: 80,
          boxShadow: '0 12px 30px rgba(0,0,0,.12)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-around',
          padding: '0 18px',
          direction: 'ltr',
          transform: `scale(${interpolate(cardS, [0, 1], [0.7, 1])})`,
          transformOrigin: '50% 100%',
        }}
      >
        {[0, 1, 2, 3, 4, 5, 6].map((i) => {
          const s = spring({frame: f - (T.reactIn + 2 + i * 3), fps, config: {damping: 9, stiffness: 180}});
          const wob = Math.sin((f - T.reactIn) * 0.25 + i) * 3;
          const isHeart = i === 6;
          const hp = isHeart ? lin(f, [T.tapHeart - 4, T.tapHeart], [1, 1.35]) : 1;
          const fly = isHeart ? heartFly : 0;
          return (
            <div key={i} style={{width: 84, height: 84, position: 'relative'}}>
              <Img
                src={staticFile(`emo${i}.png`)}
                style={{
                  width: 84,
                  height: 84,
                  transform: `translate(${fly * -330}px, ${fly * 230 - Math.sin(fly * Math.PI) * 120}px) scale(${s * hp * (1 - fly * 0.5)}) rotate(${wob}deg)`,
                  opacity: isHeart && fly >= 1 ? 0 : 1,
                }}
              />
            </div>
          );
        })}
      </div>
      {/* lifted card */}
      <div
        style={{
          position: 'absolute',
          left: 34,
          right: 34,
          top: REACT_Y + 164,
          background: '#fff',
          borderRadius: 50,
          padding: '28px 30px 34px',
          direction: 'rtl',
          boxShadow: '0 20px 40px rgba(0,0,0,.15)',
          transform: `scale(${interpolate(cardS, [0, 1], [0.92, 1])})`,
        }}
      >
        <div style={{fontSize: 30, fontWeight: 800, color: '#111', direction: 'ltr', textAlign: 'right'}}>m1p</div>
        <div style={{marginTop: 16, display: 'flex', justifyContent: 'center', position: 'relative'}}>
          <IrisCard width={590} time="0:09" />
          {f >= T.tapHeart + 13 && (
            <div
              style={{
                position: 'absolute',
                right: 40,
                bottom: -28,
                background: '#fff',
                borderRadius: 30,
                padding: '2px 12px 2px 6px',
                boxShadow: '0 3px 10px rgba(0,0,0,.2)',
                display: 'flex',
                alignItems: 'center',
                gap: 2,
                fontSize: 22,
                fontWeight: 800,
                direction: 'ltr',
                transform: `scale(${spring({frame: f - T.tapHeart - 13, fps, config: {damping: 8}})})`,
              }}
            >
              <Img src={staticFile('emo6.png')} style={{width: 42, height: 42}} /> 1
            </div>
          )}
        </div>
      </div>
      {/* menu */}
      <div style={{position: 'absolute', left: 34, right: 34, top: REACT_Y + 450, background: '#fff', borderRadius: 50, padding: '10px 40px', direction: 'rtl', transform: `translateY(${(1 - cardS) * 40}px)`}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '26px 0', fontSize: 32, color: '#222'}}>
          <I.Reply size={40} color="#3f4a3a" style={{transform: 'scaleX(-1)'}} /> رد
        </div>
        <div style={{display: 'flex', alignItems: 'center', gap: 22, padding: '26px 0', fontSize: 32, color: '#222'}}>
          <I.Dots size={40} color="#3f4a3a" /> المزيد
        </div>
      </div>
    </div>
  );
};

// ---------- phone ----------
const PHONE_W = 760;
const PHONE_H = 1560;

const Phone: React.FC = () => {
  const f = useCurrentFrame();
  const enter = useSpring(T.phoneIn, 15, 0.9);
  const ky = interpolate(enter, [0, 1], [1700, 0]);
  // camera
  const cf = [T.phoneIn, T.sheetUp + 30, T.tapMic - 6, T.tapStop + 2, T.voiceIn + 18, T.tapMusic - 8, T.trimUp + 14, T.trimDown, T.musicIn + 16, T.longPress - 4, T.reactIn + 6, T.reactOut + 4, T.outro + 4, T.outro + 26];
  const cs = [1, 1, 1.24, 1.24, 1.06, 1.14, 1.0, 1.0, 1.06, 1.06, 1.1, 1.1, 1.0, 0.55];
  const cy = [0, 0, -330, -330, -60, -260, 0, 0, -40, -40, -60, -60, 0, -80];
  const scale = interpolate(f, cf, cs, {...clamp, easing: EIO});
  const ty = interpolate(f, cf, cy, {...clamp, easing: EIO});
  const outOp = lin(f, [T.outro + 10, T.outro + 24], [1, 0]);
  const reactionBadge = f >= T.reactOut ? 1 : 0;
  // long-press "lift" of the music card in list
  return (
    <div
      style={{
        position: 'absolute',
        left: (1080 - PHONE_W) / 2,
        top: 350,
        width: PHONE_W,
        height: PHONE_H,
        transform: `translateY(${ky + ty}px) scale(${scale})`,
        opacity: outOp,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          borderRadius: 96,
          background: 'linear-gradient(145deg,#2a2a2e,#0b0b0c)',
          boxShadow: `0 0 0 3px #3a3a40, 0 40px 120px rgba(0,0,0,.7), 0 0 120px rgba(255,31,61,.25)`,
        }}
      />
      <div style={{position: 'absolute', left: 20, top: 20, width: 720, height: 1520, borderRadius: 78, overflow: 'hidden', background: '#fff', fontFamily: FONT}}>
        <Feed />
        <CommentsSheet reactionBadge={reactionBadge} />
        <TrimSheet />
        <ReactionOverlay />
        <div style={{position: 'absolute', top: 14, left: '50%', marginLeft: -70, width: 140, height: 38, borderRadius: 30, background: '#000', zIndex: 60}} />
        {/* taps (screen coords) */}
        <Tap at={T.tapComments} x={262} y={600} />
        <Tap at={T.tapMic} x={533} y={1385} />
        <Tap at={T.tapStop} x={659} y={1385} />
        <Tap at={T.tapMusic} x={52} y={1302} />
        <Tap at={T.selectIris} x={668} y={1520 - 760 + 34 + 46 + 26 + 36 + 66} />
        <Tap at={T.tapDone} x={360} y={TRIM_TOP + 1128} />
        <Tap at={T.longPress} x={360} y={SHEET_TOP + 230 + 120} long={14} />
        <Tap at={T.tapHeart} x={622} y={REACT_Y + 68} />
      </div>
    </div>
  );
};

// ---------- background ----------
const Background: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#050506', overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          width: 1600,
          height: 1600,
          left: -260 + Math.sin(f / 60) * 60,
          top: 300 + Math.cos(f / 70) * 80,
          background: 'radial-gradient(circle, rgba(255,31,61,.33), rgba(255,31,61,0) 60%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: 1200,
          height: 1200,
          right: -500,
          top: -400,
          background: 'radial-gradient(circle, rgba(247,197,49,.14), rgba(0,0,0,0) 60%)',
        }}
      />
      {/* floating waveform rings */}
      <svg width={1080} height={1920} style={{position: 'absolute', inset: 0, opacity: 0.18}}>
        {new Array(40).fill(0).map((_, i) => {
          const x = 30 + i * 26;
          const h = 30 + 60 * Math.abs(Math.sin(f * 0.08 + i * 0.6));
          return <rect key={i} x={x} y={1840 - h} width={10} height={h} rx={5} fill={i % 3 === 0 ? YEL : RED} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- captions ----------
const STEPS = [
  {n: '١', title: 'افتح التعليقات', sub: 'القائمة تطلع من تحت… وبعدها يظهر الباقي', a: T.phoneIn + 14, b: T.tapMic - 18, icon: <I.Comment size={44} color="#fff" stroke={2.4} />},
  {n: '٢', title: 'علّق بصوتك', sub: 'اضغط المايك وسجّل تعليق صوتي حتى 30 ثانية', a: T.tapMic - 18, b: T.tapMusic - 18, icon: <I.Mic size={44} color="#fff" stroke={2.4} />},
  {n: '٣', title: 'أو علّق بموسيقى', sub: 'اختر من ألبومك، قصّ المقطع، واختر تصميم البطاقة', a: T.tapMusic - 18, b: T.longPress - 18, icon: <I.Note size={44} color="#fff" />},
  {n: '٤', title: 'تفاعل على الموسيقى', sub: 'اضغط مطوّلاً على بطاقة الموسيقى واختر إيموجي', a: T.longPress - 18, b: T.outro + 6, icon: <I.Heart size={44} color="#fff" filled />},
];

const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return (
    <>
      <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 470, background: 'linear-gradient(#050506 62%, rgba(5,5,6,0))', zIndex: 5}} />
      {STEPS.map((s, i) => {
        if (f < s.a + 5 || f > s.b + 5) return null;
        const inS = spring({frame: f - s.a - 6, fps, config: {damping: 15, stiffness: 160}});
        const out = lin(f, [s.b - 4, s.b + 4], [0, 1], EIO);
        const op = inS * (1 - out);
        return (
          <div key={i} style={{position: 'absolute', right: 70, left: 70, top: 96, direction: 'rtl', zIndex: 10, opacity: op, transform: `translateX(${(1 - inS) * -80 + out * 80}px)`}}>
            <div style={{display: 'flex', alignItems: 'center', gap: 26}}>
              <div style={{position: 'relative', width: 120, height: 120, flexShrink: 0}}>
                <div style={{position: 'absolute', inset: 0, borderRadius: 34, background: `linear-gradient(145deg, ${RED}, #8a0016)`, boxShadow: `0 0 40px rgba(255,31,61,.55)`, transform: `rotate(${(1 - inS) * 40}deg) scale(${inS})`}} />
                <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{s.icon}</div>
                <div style={{position: 'absolute', top: -14, right: -14, width: 50, height: 50, borderRadius: 99, background: YEL, color: '#111', fontSize: 32, fontWeight: 800, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, lineHeight: 1, paddingTop: 4}}>
                  {s.n}
                </div>
              </div>
              <div style={{fontFamily: FONT}}>
                <div style={{fontSize: 74, fontWeight: 800, color: '#fff', lineHeight: 1.15}}>{s.title}</div>
                <div style={{fontSize: 34, fontWeight: 500, color: '#c9c9cf', marginTop: 8, opacity: lin(f, [s.a + 6, s.a + 16], [0, 1])}}>{s.sub}</div>
              </div>
            </div>
          </div>
        );
      })}
      <ReactionNote />
    </>
  );
};

// note that reactions belong to music only
const ReactionNote: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = T.reactIn + 8;
  if (f < a - 2 || f > T.outro + 16) return null;
  const out = lin(f, [T.outro + 4, T.outro + 14], [0, 1]);
  const chips = [
    {label: 'الموسيقى', ok: true, icon: <I.Note size={30} color="#111" />},
    {label: 'التعليق النصي', ok: false, icon: <I.Comment size={30} color="#fff" />},
    {label: 'التعليق الصوتي', ok: false, icon: <I.Mic size={30} color="#fff" />},
  ];
  return (
    <div style={{position: 'absolute', left: 50, right: 50, top: 330, zIndex: 11, display: 'flex', gap: 16, justifyContent: 'center', direction: 'rtl', fontFamily: FONT, opacity: 1 - out}}>
      {chips.map((c, i) => {
        const s = spring({frame: f - a - i * 5, fps, config: {damping: 12, stiffness: 170}});
        return (
          <div
            key={c.label}
            style={{
              transform: `scale(${s})`,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              padding: '12px 22px',
              borderRadius: 50,
              background: c.ok ? YEL : 'rgba(255,255,255,.1)',
              border: c.ok ? 'none' : '2px solid rgba(255,255,255,.25)',
              color: c.ok ? '#111' : '#bbb',
              fontSize: 30,
              fontWeight: 800,
              textDecoration: c.ok ? 'none' : 'line-through',
              boxShadow: c.ok ? '0 0 30px rgba(247,197,49,.5)' : 'none',
            }}
          >
            {c.icon}
            {c.label}
            <div style={{width: 34, height: 34, borderRadius: 99, background: c.ok ? '#16a34a' : RED, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              {c.ok ? <I.Check size={22} color="#fff" stroke={3.5} /> : <I.XMark size={20} color="#fff" stroke={3.5} />}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------- intro / outro ----------
const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f > T.phoneIn + 20) return null;
  const s = spring({frame: f - 2, fps, config: {damping: 12, stiffness: 120}});
  const out = lin(f, [T.phoneIn - 8, T.phoneIn + 12], [0, 1], EIO);
  const t1 = spring({frame: f - 14, fps, config: {damping: 15}});
  const t2 = spring({frame: f - 22, fps, config: {damping: 15}});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', fontFamily: FONT, direction: 'rtl', opacity: 1 - out, transform: `translateY(${-out * 300}px) scale(${1 - out * 0.2})`}}>
      <Img src={staticFile('logo.png')} style={{width: 520, transform: `scale(${s}) rotate(${(1 - s) * -15}deg)`, filter: `drop-shadow(0 0 ${40 + 20 * Math.sin(f / 5)}px rgba(255,31,61,.6))`}} />
      <div style={{marginTop: 50, fontSize: 40, color: YEL, fontWeight: 700, opacity: t1, transform: `translateY(${(1 - t1) * 40}px)`}}>ميزة في وتينو</div>
      <div style={{marginTop: 10, fontSize: 86, color: '#fff', fontWeight: 800, textAlign: 'center', lineHeight: 1.25, opacity: t2, transform: `translateY(${(1 - t2) * 50}px)`}}>
        علّق بصوتك
        <br />
        <span style={{color: RED}}>أو بموسيقى</span>
      </div>
    </AbsoluteFill>
  );
};

const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < T.outro + 8) return null;
  const s = spring({frame: f - T.outro - 10, fps, config: {damping: 12, stiffness: 120}});
  const t1 = spring({frame: f - T.outro - 18, fps, config: {damping: 15}});
  const t2 = spring({frame: f - T.outro - 26, fps, config: {damping: 15}});
  return (
    <AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', fontFamily: FONT, direction: 'rtl', zIndex: 20}}>
      <Img src={staticFile('logo.png')} style={{width: 460, transform: `scale(${s})`, filter: `drop-shadow(0 0 50px rgba(255,31,61,.6))`}} />
      <div style={{marginTop: 40, fontSize: 70, color: '#fff', fontWeight: 800, opacity: t1, transform: `translateY(${(1 - t1) * 40}px)`, display: 'flex', gap: 20, alignItems: 'center'}}>
        <I.Mic size={60} color={RED} stroke={2.4} /> صوتك. <I.Note size={60} color={YEL} /> موسيقاك.
      </div>
      <div style={{marginTop: 18, fontSize: 44, color: '#c9c9cf', fontWeight: 700, opacity: t2, transform: `translateY(${(1 - t2) * 40}px)`}}>جرّبها الآن في التعليقات</div>
    </AbsoluteFill>
  );
};

export const Main: React.FC = () => {
  useFonts();
  return (
    <AbsoluteFill style={{fontFamily: FONT}}>
      <Background />
      <Phone />
      <Captions />
      <Intro />
      <Outro />
      <Audio src={staticFile('audio.wav')} />
    </AbsoluteFill>
  );
};
