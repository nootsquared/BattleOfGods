"""Repaint scanned sources as brushed, inked game textures. Usage: paint.py name"""
import cv2, numpy as np, sys, math, random
S = r"C:\BattleOfGods\Art\textures\src" + "\\"; O = r"C:\BattleOfGods\Art\textures" + "\\"; N = 2048
def rd(f, g=False):
    im = cv2.resize(cv2.imread(S+f+".jpg", 0 if g else 1), (N, N), interpolation=cv2.INTER_AREA).astype(np.float32)/255; return im
def wrap(f, im, p=48): q = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_WRAP); return f(q)[p:-p, p:-p]
def blur(im, s): return wrap(lambda q: cv2.GaussianBlur(q, (0, 0), s), im, min(N, int(s*4)+4))
def kuwahara(im, r):
    """brush-like smoothing: each pixel takes its calmest neighbouring quadrant"""
    def f(q):
        g = q if q.ndim == 3 else q[..., None]; L = g.mean(2); k = r+1; best = None; out = np.zeros_like(g)
        for dy in (0, 1):
            for dx in (0, 1):
                an = (0 if dx else r, 0 if dy else r); m = cv2.blur(g, (k, k), anchor=an); m = m if m.ndim == 3 else m[..., None]; v = cv2.blur(L*L, (k, k), anchor=an)-cv2.blur(L, (k, k), anchor=an)**2
                if best is None: best = v; out = m.copy()
                else: w = v < best; best = np.where(w, v, best); out[w] = m[w]
        return out if q.ndim == 3 else out[..., 0]
    return wrap(f, im)
def norm(x, a=2, b=98): lo, hi = np.percentile(x, (a, b)); return np.clip((x-lo)/(hi-lo+1e-6), 0, 1)
def lines(g, r=9): k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)); return wrap(lambda q: cv2.morphologyEx(q, cv2.MORPH_BLACKHAT, k), g)
def ramp(x, stops):
    xs = [s[0] for s in stops]; return np.stack([np.interp(x, xs, [s[1][c] for s in stops]) for c in (2, 1, 0)], -1).astype(np.float32)
def steps(x, n, soft=.35):
    y = x*n; f = np.floor(y); t = np.clip((y-f-.5)/soft+.5, 0, 1); return (f+t)/n
def tone(x): return .5*steps(x, 5)+.5*x
def save(n, im): cv2.imwrite(O+n+".png", np.clip(im*255+.5, 0, 255).astype(np.uint8))
def mix(a, b, m): return a*(1-m[..., None])+np.array(b[::-1], np.float32)*m[..., None]
def nrm(n, out, k, r=4):
    m = kuwahara(rd(n), r); m = m*2-1; m[..., :2] = m[..., 1:]*0+m[..., :2] if False else m[..., :2]; v = m[..., ::-1].copy(); v[..., :2] *= k; v /= np.linalg.norm(v, axis=2, keepdims=True)+1e-6; save(out, v[..., ::-1]*.5+.5)
def marble():
    a = norm(rd("Marble001_d", 1)); b = norm(rd("Marble012_d", 1)); x = tone(kuwahara(.65*a+.35*blur(b, 6), 7)); x = kuwahara(x, 5)
    c = ramp(x, [(0, (.62, .55, .53)), (.35, (.78, .71, .64)), (.62, (.88, .82, .73)), (1, (.97, .93, .85))])
    st = norm(blur(rd("marble_cliff_03_d")[..., 2]-rd("marble_cliff_03_d")[..., 0], 40)); c = mix(c, (.80, .62, .40), .20*st**2)                   # iron staining
    v = norm(blur(lines(b, 25), 1.2), 50, 99.6); v2 = norm(blur(lines(a, 13), 1), 60, 99.7); c = mix(c, (.42, .37, .45), .55*np.clip(v*1.5-.35, 0, 1)); c = mix(c, (.55, .38, .22), .45*np.clip(v2*1.6-.6, 0, 1)); save("T_Marble_D", c); nrm("Rock035_n", "T_Marble_N", .30)
def basalt():
    a = norm(rd("Rock030_d", 1)); b = norm(rd("marble_cliff_03_d", 1)); h = norm(rd("Rock030_h", 1)); x = kuwahara(tone(kuwahara(.5*a+.25*b+.25*h, 7)), 5)
    c = ramp(x, [(0, (.085, .075, .10)), (.4, (.155, .14, .165)), (.7, (.215, .195, .21)), (1, (.31, .28, .275))])
    k = norm(blur(lines(b, 21), 1), 70, 99.6); c = mix(c, (.045, .03, .045), .5*np.clip(k*1.8-.5, 0, 1)); s = norm(blur(lines(1-a, 9), .8), 80, 99.9); c = mix(c, (.42, .38, .36), .4*np.clip(s*1.6-.7, 0, 1)); save("T_Basalt_D", c); nrm("Rock030_n", "T_Basalt_N", .75)
def relief():
    a = norm(rd("sand_01_d", 1)); b = norm(rd("Marble020_d", 1)); x = kuwahara(tone(kuwahara(.6*a+.4*b, 7)), 5); c = ramp(x, [(0, (.46, .34, .24)), (.45, (.66, .53, .38)), (1, (.86, .74, .55))]); k = norm(blur(lines(b, 17), 1), 65, 99.7); c = mix(c, (.30, .19, .13), .6*np.clip(k*1.6-.5, 0, 1)); save("T_Relief_D", c); nrm("Rock035_n", "T_Relief_N", .5)
def sand():
    a = norm(rd("Ground054_d", 1)); g = norm(rd("gravelly_sand_d", 1)); d = norm(rd("coast_sand_01_h", 1)); x = kuwahara(tone(kuwahara(.45*a+.25*g+.3*d, 5)), 4); c = ramp(x, [(0, (.50, .35, .21)), (.4, (.70, .53, .34)), (.7, (.80, .64, .43)), (1, (.90, .77, .56))])
    k = norm(lines(norm(rd("coast_sand_01_d", 1)), 9), 85, 99.9); c = mix(c, (.33, .21, .14), .7*np.clip(k*1.7-.6, 0, 1)); save("T_Sand_D", c); nrm("coast_sand_01_n", "T_Sand_N", .7, 3)
    k = norm(lines(norm(rd("dry_ground_01_d", 1)), 13), 70, 99.5); save("T_Cracks", np.repeat(kuwahara(np.clip(k*1.5-.25, 0, 1), 3)[..., None], 3, 2))
def cloth():
    w = norm(rd("rough_linen_h", 1)); a = norm(blur(rd("Marble020_d", 1), 14)); c = ramp(np.clip(.25+.55*tone(a)+.2*(w-.5), 0, 1), [(0, (.27, .03, .05)), (.5, (.50, .07, .065)), (1, (.68, .15, .09))]); save("T_Cloth_D", c); nrm("rough_linen_n", "T_Cloth_N", .6, 2)
def hatch():
    n = 1024; out = np.zeros((n, n, 3), np.float32)
    for ch, (ang, gap, seed) in enumerate(((32, 26, 1), (32, 13, 2), (-41, 19, 3))):               # sparse, dense, crossing
        r = random.Random(seed); im = np.zeros((n, n), np.float32); a = math.radians(ang); d = np.array([math.cos(a), math.sin(a)]); q = np.array([-d[1], d[0]])
        for _ in range(int(n*n/(gap*95))):
            p = np.array([r.uniform(0, n), r.uniform(0, n)]); s = round(p @ q/gap)*gap+r.uniform(-2.2, 2.2); p = d*(p @ d)+q*s; L = r.uniform(70, 170); w = r.uniform(1.6, 3.4); bow = r.uniform(-5, 5); m = 70
            for i in range(m):
                t = i/(m-1); c = p+d*L*t+q*bow*4*t*(1-t); rad = w*math.sin(math.pi*min(1, .12+t*.88))**.6
                for ox in (-n, 0, n):
                    for oy in (-n, 0, n):
                        x, y = c[0]+ox, c[1]+oy
                        if -9 < x < n+9 and -9 < y < n+9: cv2.circle(im, (int(x*8), int(y*8)), int(max(.5, rad)*8), r.uniform(.8, 1), -1, cv2.LINE_AA, 3)
        out[..., 2-ch] = im
    save("T_Hatch", out)
def banner():
    W, H = 1024, 3072; SS = 2; im = np.zeros((H*SS, W*SS, 3), np.uint8); bg = cv2.resize(cv2.imread(O+"T_Cloth_D.png") if False else np.full((8, 8, 3), (17, 18, 128), np.uint8), (W*SS, H*SS)); im[:] = bg
    au, dk, lt = (60, 150, 222), (28, 62, 128), (140, 214, 250); P = lambda pts: np.array([[int(x*SS), int(y*SS)] for x, y in pts], np.int32); r = random.Random(4)
    def poly(pts, col=au, ink=7): cv2.fillPoly(im, [P(pts)], col, cv2.LINE_AA); cv2.polylines(im, [P(pts)], True, (14, 8, 30), ink*SS, cv2.LINE_AA)
    for x0, x1 in ((46, 74), (92, 100)):                                                                  # woven side borders
        for a, b in ((x0, x1), (W-x1, W-x0)): cv2.rectangle(im, (a*SS, 0), (b*SS, H*SS), au, -1)
    def key(y):
        n = 9; u = (W-240)/n
        for i in range(n):
            X = 120+i*u; pts = [(X, y+90), (X, y), (X+u*.78, y), (X+u*.78, y+64), (X+u*.32, y+64), (X+u*.32, y+34)]; cv2.polylines(im, [P(pts)], False, au, 13*SS, cv2.LINE_AA)
        cv2.rectangle(im, (110*SS, int((y+88)*SS)), ((W-110)*SS, int((y+102)*SS)), au, -1)
    key(130); key(2300); cx, cy = 512, 1010
    for i in range(24):                                                                                  # rays, long/short, flame-bent alternately
        a = 2*math.pi*i/24-math.pi/2; L = 372 if i % 2 == 0 else 318; t = np.array([math.cos(a), math.sin(a)]); q = np.array([-t[1], t[0]]); c = np.array([cx, cy]); b = 0
        poly([c+t*262-q*19, c+t*(L*.86)-q*9+q*b, c+t*L, c+t*(L*.86)+q*9+q*b, c+t*262+q*19], au, 5)
    cv2.circle(im, (cx*SS, cy*SS), 246*SS, (14, 8, 30), -1, cv2.LINE_AA); cv2.circle(im, (cx*SS, cy*SS), 238*SS, au, -1, cv2.LINE_AA); cv2.circle(im, (cx*SS, cy*SS), 214*SS, (15, 12, 84), -1, cv2.LINE_AA)
    # open casting hand
    sh = np.zeros((H*SS, W*SS), np.uint8)
    def cap(a, b, ra, rb):
        for i in range(60): t = i/59; cv2.circle(sh, (int((a[0]+(b[0]-a[0])*t)*SS), int((a[1]+(b[1]-a[1])*t)*SS)), int((ra+(rb-ra)*t)*SS), 255, -1)
    for a, b, ra, rb in (((452, 1010), (418, 885), 25, 19), ((490, 995), (478, 845), 26, 19), ((530, 995), (540, 850), 26, 19), ((566, 1010), (598, 895), 24, 17), ((455, 1085), (366, 1008), 28, 20)): cap(a, b, ra, rb)
    cv2.fillPoly(sh, [P([(428, 1000), (588, 1000), (582, 1100), (556, 1150), (550, 1205), (466, 1205), (462, 1150), (430, 1100)])], 255); sh = cv2.GaussianBlur(sh, (0, 0), 5*SS); sh = ((sh > 127)*255).astype(np.uint8); e = cv2.dilate(sh, np.ones((15*SS, 15*SS))); im[e > 0] = (14, 8, 30); im[sh > 0] = au
    lit = np.roll(np.roll(sh, 9*SS, 1), 9*SS, 0); im[(sh > 0) & (lit == 0)] = lt; lo = np.roll(np.roll(sh, -10*SS, 1), -8*SS, 0); im[(sh > 0) & (lo == 0)] = dk
    for i in range(12): a = 2*math.pi*i/12; t = np.array([math.cos(a), math.sin(a)]); q = np.array([-t[1], t[0]]); c = np.array([508, 1070]); poly([c+t*20-q*6, c+t*42, c+t*20+q*6], (14, 14, 70), 1)
    cv2.circle(im, (508*SS, 1070*SS), 15*SS, (14, 14, 70), -1, cv2.LINE_AA)
    for sg in (-1, 1):                                                                                   # laurel sprays climbing beneath
        for i in range(13):
            t = i/12; x = cx+sg*(40+300*math.sin(t*1.75)); y = 1880-430*t; a = math.atan2(-430, sg*300*1.75*math.cos(t*1.75))
            for s in (-1, 1):
                b = a+s*.62; d = np.array([math.cos(b), math.sin(b)]); q = np.array([-d[1], d[0]]); L = 88*(1-.35*t)*r.uniform(.92, 1.06); c = np.array([x, y]); poly([c, c+d*L*.35+q*17, c+d*L*.75+q*12, c+d*L, c+d*L*.75-q*12, c+d*L*.35-q*17], au if s > 0 else (45, 118, 186), 4)
    im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255; w = cv2.resize(rd("rough_linen_h", 1), (W, W)); w = np.tile(norm(w), (3, 1)); a = np.tile(cv2.resize(norm(blur(rd("Marble020_d", 1), 14)), (W, W)), (3, 1)); f = np.tile(cv2.resize(norm(rd("Rock030_d", 1)), (W, W)), (3, 1))
    g = (im[..., 1] > .33).astype(np.float32); im *= (.80+.30*tone(a)+.14*(w-.5))[..., None]; wear = cv2.GaussianBlur(((f > .86)).astype(np.float32), (0, 0), 1.2)*g; im = im*(1-.75*wear[..., None])+np.array((.07, .07, .42), np.float32)*.75*wear[..., None]   # gold thread rubbed away
    yy = np.linspace(0, 1, H)[:, None]; im *= (1-.28*np.clip((yy-.72)/.28, 0, 1)*(.5+.8*f))[..., None]; save("T_Banner_D", im)
globals()[sys.argv[1]](); print("ok", sys.argv[1])
