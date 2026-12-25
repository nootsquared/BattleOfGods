"""outline map of every paving stone, read by both ground and stone shaders: R how buried, G distance to the stone's edge (inside > .5), B free"""
import numpy as np, cv2
z = np.load(r"C:\BattleOfGods\Art\blend\paving_tops.npz"); P = z["P"]; W = float(z["W"]); N = 8192; m = np.zeros((N, N), "u1"); q = ((P/W+.5)*N-.5)
for a in q: cv2.fillPoly(m, [np.round(a*16).astype("i4")], 255, cv2.LINE_8, 4)
px = W/N; di = cv2.distanceTransform(m, cv2.DIST_L2, 5)*px; do = cv2.distanceTransform(255-m, cv2.DIST_L2, 5)*px; d = cv2.GaussianBlur((di-do).astype("f4"), (0, 0), .8); g = np.clip(.5+d/.8, 0, 1); b = cv2.resize(z["bury"].astype("f4"), (N, N), interpolation=cv2.INTER_CUBIC); r = np.clip(.5+b*.5, 0, 1)
o = np.dstack([np.zeros_like(g), g, r]); o = o[::-1]; cv2.imwrite(r"C:\BattleOfGods\Art\textures\T_Ground_P.png", (o*255+.5).astype("u1")); print("paved", (m > 0).mean(), "bury", b.min(), b.max())          # measured: Blender (x, y) arrives in Unreal as (x, -y)
