"""python hero_calm.py Gear|Cloth|Shield : repaint the finished colour in flat calm strokes; edges of trim, suns, laurels and cracks stay. Always starts from the untouched copy"""
import sys, os, shutil, numpy as np, cv2
T = "C:/BattleOfGods/Art/textures/"; n = sys.argv[1]; P = f"{T}T_Hero_{n}_D.png"; O = f"C:/BattleOfGods/Art/hero/raw_{n}_D.png"
if not os.path.exists(O): shutil.copy(P, O)
im = cv2.imread(O, cv2.IMREAD_UNCHANGED); a = im[..., 3:] if im.shape[2] == 4 else None; lab = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2LAB); k = dict(Gear=(26, 5), Cloth=(20, 5), Shield=(16, 3))[n]
for _ in range(k[1]): lab = cv2.bilateralFilter(lab, 13, k[0], 6)
L = lab[..., 0].astype(np.float32); w = 17.; q = L/w; f = q-np.floor(q); s = np.clip((f-.5)/.34+.5, 0, 1); s = s*s*(3-2*s); L2 = (np.floor(q)+s)*w; lab[..., 0] = np.clip(L*.45+L2*.55, 0, 255).astype(np.uint8)          # soft flat tones
o = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR); o = np.clip(o.astype(np.float32)*.9+cv2.medianBlur(o, 5)*.1, 0, 255).astype(np.uint8); cv2.imwrite(P, np.dstack([o, a]) if a is not None else o); print("calm", n)
