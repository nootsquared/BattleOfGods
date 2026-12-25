"""giant_see.py out.png names "cam" ... : pictures of the raw parts together"""
import sys; from giant_lib import *
def get(n): d=np.load(W+(rf"\{n}.npz" if n.startswith("SM") else rf"\_{n}.npz")); return d['P'].astype(float),d['Q']
if __name__=="__main__": shoot([get(n) for n in sys.argv[2].split(',')],[tuple(float(q) for q in c.split(',')) for c in sys.argv[3:]],sys.argv[1])
