# straight behind, from the left and from the right: standing, running, shooting. -> Saved/_a.png
P=../../Saved; i=0
for z in 0 -35 35; do X="-HAz=$z -HDs=205 -HHg=45 -HFv=50" W=640 HH=640 J=3 LG=0 TO=80 bash demo.sh stand standrun shoot | grep -v "exit 0"; j=0; for n in stand_00 standrun_01 standrun_04 shoot_04; do cp $P/Hero/$n.png $P/_v${i}_$j.png; j=$((j+1)); done; i=$((i+1)); done
python -c "
import cv2,numpy as np
cv2.imwrite('$P/_a.png',np.vstack([np.hstack([cv2.resize(cv2.imread('$P/_v%d_%d.png'%(i,j)),(500,500)) for j in range(4)]) for i in range(3)]))"; rm -f $P/_v?_?.png
