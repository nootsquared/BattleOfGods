"""The line of the jaw, shared by the sculpt and the face paint: height of the bone edge for every depth, metres; the face looks to -y."""
import numpy as np
Y=[-.180,-.160,-.130,-.105,-.082,-.070,-.062,-.056]; Z=[1.556,1.558,1.565,1.573,1.583,1.592,1.606,1.630]
def edge(y): return np.interp(y,Y,Z)
