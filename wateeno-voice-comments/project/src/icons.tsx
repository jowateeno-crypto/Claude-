import React from 'react';

type P = {size?: number; color?: string; stroke?: number; style?: React.CSSProperties};

const S: React.FC<P & {children: React.ReactNode; fill?: string}> = ({size = 32, color = '#111', stroke = 2, style, children, fill = 'none'}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill={fill} stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" style={style}>
    {children}
  </svg>
);

export const Heart: React.FC<P & {filled?: boolean}> = (p) => (
  <S {...p} fill={p.filled ? p.color : 'none'}>
    <path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.2 0 3.6 1.3 5.3 3.2 1.7-1.9 3.1-3.2 5.3-3.2 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z" />
  </S>
);
export const Comment: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M4 4h16v12H9l-5 4z" />
    <circle cx="8.5" cy="10" r=".6" fill={p.color} />
    <circle cx="12" cy="10" r=".6" fill={p.color} />
    <circle cx="15.5" cy="10" r=".6" fill={p.color} />
  </S>
);
export const Repost: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M4 10V8a2 2 0 0 1 2-2h13l-3-3M20 14v2a2 2 0 0 1-2 2H5l3 3" />
  </S>
);
export const Send: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M3 4l18 8-18 8 3-8zM6 12h15" />
  </S>
);
export const SendFilled: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    <path d="M3 3.5l18.5 8.5L3 20.5l2.8-8.5z" fill={p.color ?? '#fff'} />
  </svg>
);
export const Mic: React.FC<P> = (p) => (
  <S {...p}>
    <rect x="9" y="2.5" width="6" height="12" rx="3" fill={p.color} />
    <path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21" />
  </S>
);
export const Smile: React.FC<P> = (p) => (
  <S {...p}>
    <circle cx="12" cy="12" r="9.5" />
    <path d="M8 14.5c1 1.4 2.4 2 4 2s3-.6 4-2" />
    <circle cx="9" cy="9.5" r=".8" fill={p.color} />
    <circle cx="15" cy="9.5" r=".8" fill={p.color} />
  </S>
);
export const Close: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M5 5l14 14M19 5L5 19" />
  </S>
);
export const Expand: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M14 4h6v6M10 20H4v-6M20 4l-7 7M4 20l7-7" />
  </S>
);
export const Sort: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M8 20V4L4 8M16 4v16l4-4" />
  </S>
);
export const Trash: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3" />
  </S>
);
export const Note: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    <path d="M10 3v11.2A3.5 3.5 0 1 0 12 17V8l7-2V3z" fill={p.color ?? '#111'} />
  </svg>
);
export const Play: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    <path d="M7 4.5v15l12.5-7.5z" fill={p.color ?? '#111'} />
  </svg>
);
export const Pause: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    <rect x="6" y="4.5" width="4" height="15" rx="1" fill={p.color ?? '#111'} />
    <rect x="14" y="4.5" width="4" height="15" rx="1" fill={p.color ?? '#111'} />
  </svg>
);
export const Check: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M4 12.5l5 5L20 6.5" />
  </S>
);
export const Dots: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    {[5, 12, 19].map((x) => (
      <circle key={x} cx={x} cy="12" r="2" fill={p.color ?? '#111'} />
    ))}
  </svg>
);
export const Reply: React.FC<P> = (p) => (
  <svg width={p.size ?? 32} height={p.size ?? 32} viewBox="0 0 24 24" style={p.style}>
    <path d="M21 18c-2-5-6-7.5-11-7.5V6L3 12.5 10 19v-4.5c4.5 0 8 1 11 3.5z" fill={p.color ?? '#111'} />
  </svg>
);
export const Sliders: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M4 7h10M18 7h2M4 17h4M12 17h8M4 12h6M14 12h6" />
    <circle cx="16" cy="7" r="2" />
    <circle cx="10" cy="17" r="2" />
    <circle cx="12" cy="12" r="0" />
  </S>
);
export const Verified: React.FC<P> = (p) => (
  <svg width={p.size ?? 24} height={p.size ?? 24} viewBox="0 0 24 24" style={p.style}>
    <path d="M12 1.8l2.6 1.9 3.2-.1 1 3 2.6 1.9-1 3.1 1 3.1-2.6 1.9-1 3-3.2-.1L12 22.2l-2.6-1.9-3.2.1-1-3-2.6-1.9 1-3.1-1-3.1 2.6-1.9 1-3 3.2.1z" fill={p.color ?? '#3b82f6'} />
    <path d="M7.5 12.2l3 3 6-6" fill="none" stroke="#fff" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" />
  </svg>
);
export const Globe: React.FC<P> = (p) => (
  <S {...p}>
    <circle cx="12" cy="12" r="9" />
    <path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18" />
  </S>
);
export const XMark: React.FC<P> = (p) => (
  <S {...p}>
    <path d="M6 6l12 12M18 6L6 18" />
  </S>
);
