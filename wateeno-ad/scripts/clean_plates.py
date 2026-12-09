# Builds clean plates + sprites so game pieces can really move (no cut-out squares):
#   carrom: board without the striker, aim line and the first black coin; round sprites of the striker and coin
#   chess : board with the moving pieces' squares emptied; keyed (transparent) sprites of each moving piece
import numpy as np, cv2, json
from PIL import Image
A = 'assets/'; O = 'assets/plates/'

def disk(shape, cx, cy, r, feather=2.0):
    yy, xx = np.mgrid[:shape[0], :shape[1]]; d = np.hypot(xx - cx, yy - cy)
    return np.clip((r - d) / feather + .5, 0, 1)

def sprite(img, cx, cy, r, name):
    x0, y0, s = int(cx - r - 2), int(cy - r - 2), int(2 * r + 4)
    crop = img[y0:y0 + s, x0:x0 + s].astype(np.float32)
    a = disk(crop.shape, cx - x0, cy - y0, r, 1.2)
    rgba = np.dstack([crop, a * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(O + name + '.png'); return {'x': x0, 'y': y0, 's': s}

# ---------- carrom ----------
im = np.array(Image.open(A + 'game-carrom.jpg').convert('RGB')); out = im.astype(np.float32).copy()
meta = {}
meta['striker'] = sprite(im, 207.5, 1083.5, 26.5, 'carrom-striker')
meta['coin'] = sprite(im, 408.0, 1100.0, 21.0, 'carrom-coin')
def patch_shift(mask, dx, dy):
    global out
    src = np.roll(np.roll(im.astype(np.float32), dy, 0), dx, 1)
    out = out * (1 - mask[..., None]) + src * mask[..., None]
H, Wd = im.shape[:2]
patch_shift(disk((H, Wd), 209, 1086, 34, 4), 0, 78)                      # striker: copy from 78 px above (the base lines are vertical)
m = np.zeros((H, Wd), np.float32); m[1074:1094, 232:342] = 1; m = cv2.GaussianBlur(m, (0, 0), 2)
patch_shift(m, 0, 26)                                                    # aim line: wood from just above
# coin sits on the centre ring: refill it from the same ring 20 degrees round (a circle maps onto itself), so the ring lines stay crisp
RC, dth = (540.0, 1188.0), np.radians(-20)
yy, xx = np.mgrid[:H, :Wd].astype(np.float32); dx, dy = xx - RC[0], yy - RC[1]
mx = (RC[0] + dx * np.cos(dth) - dy * np.sin(dth)).astype(np.float32); my = (RC[1] + dx * np.sin(dth) + dy * np.cos(dth)).astype(np.float32)
rot = cv2.remap(im, mx, my, cv2.INTER_CUBIC).astype(np.float32)
wood = np.roll(out, 75, 1)                                               # plain wood with the grain running the same way
lw, lr = wood.mean(2), rot.mean(2); line = np.clip((lw - lr - 12) / 40, 0, 1)[..., None]   # keep only the ring lines from the rotated copy
fill = wood * (1 - line) + rot * line
mk = disk((H, Wd), 410, 1103, 29, 4)[..., None]; out = out * (1 - mk) + fill * mk
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(O + 'carrom-clean.jpg', quality=95)

# ---------- chess ----------
im = np.array(Image.open(A + 'game-chess.jpg').convert('RGB')).astype(np.float32); out = im.copy()
SQ, X0, Y0 = 118.5, 66, 299
def sqbox(f, r): return int(round(X0 + f * SQ)), int(round(Y0 + r * SQ)), int(round(X0 + (f + 1) * SQ)), int(round(Y0 + (r + 1) * SQ))
def bg(f, r):
    x0, y0, x1, y1 = sqbox(f, r); return np.median(im[y0 + 20:y1 - 20, x0 + 3:x0 + 8].reshape(-1, 3), 0)
PIECES = {'wp_e2': (4, 6), 'bp_e7': (4, 1), 'wp_d2': (3, 6)}
for name, (f, r) in PIECES.items():
    x0, y0, x1, y1 = sqbox(f, r); b = bg(f, r); crop = im[y0:y1, x0:x1]
    d = np.abs(crop - b).max(2); near = (d < 22).astype(np.uint8)
    # background = near-square-colour pixels connected to the border; everything enclosed by the outline is piece
    ff = near.copy(); m2 = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
    for (sx, sy) in [(1, 1), (ff.shape[1] - 2, 1), (1, ff.shape[0] - 2), (ff.shape[1] - 2, ff.shape[0] - 2)]: cv2.floodFill(ff, m2, (sx, sy), 2)
    bgm = ff == 2; a = np.where(bgm, np.clip((d - 3) / 19, 0, 1), 1.0)
    a[:3] = a[-3:] = 0; a[:, :3] = a[:, -3:] = 0
    col = (crop - (1 - a[..., None]) * b) / np.maximum(a[..., None], 1e-3)
    rgba = np.dstack([np.where(a[..., None] > 0, col, b), a * 255]).clip(0, 255).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(O + f'chess-{name}.png')
    out[y0 + 2:y1 - 2, x0 + 2:x1 - 2] = b   # empty the square: squares are flat colour
    meta['chess_' + name] = {'x': x0, 'y': y0, 'bg': [int(v) for v in b]}
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(O + 'chess-clean.jpg', quality=95)
# ---------- ludo: empty dice tray (exact panel colour), the die is drawn live ----------
im = np.array(Image.open(A + 'game-ludo.jpg').convert('RGB')); bgc = np.median(im[1525:1540, 470:610].reshape(-1, 3), 0)
im[1543:1624, 500:581] = bgc; Image.fromarray(im).save(O + 'ludo-clean.jpg', quality=95); meta['ludo_bg'] = [int(v) for v in bgc]
# ---------- jackaroo: the 8 of hearts leaves the hand; round-cornered card sprite ----------
im = np.array(Image.open(A + 'game-jackaroo.jpg').convert('RGB')); x0, y0, x1, y1 = 801, 1901, 1047, 2023
crop = im[y0:y1, x0:x1].astype(np.float32); hh, ww = crop.shape[:2]
yy, xx = np.mgrid[:hh, :ww]; rad = 13
dx = np.maximum(0, np.maximum(rad - xx, xx - (ww - 1 - rad))); dy = np.maximum(0, np.maximum(rad - yy, yy - (hh - 1 - rad)))
a = np.clip(rad - np.hypot(dx, dy) + .5, 0, 1)
Image.fromarray(np.dstack([crop, a * 255]).astype(np.uint8), 'RGBA').save(O + 'jack-card.png')
bgc = np.median(im[1880:1895, 820:1030].reshape(-1, 3), 0); im[y0 - 3:y1 + 3, x0 - 4:x1 + 2] = bgc
Image.fromarray(im).save(O + 'jack-clean.jpg', quality=95); meta['jack_card'] = [x0, y0, x1 - x0, y1 - y0]
json.dump(meta, open(O + 'plates.json', 'w')); print(json.dumps(meta))
