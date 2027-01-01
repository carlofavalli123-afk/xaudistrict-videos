import cv2,numpy as np,glob,sys
f=sorted(glob.glob('st_*.jpg'),key=lambda s:float(s[3:-4]));I=[cv2.resize(cv2.imread(x),(440,782),interpolation=cv2.INTER_AREA) for x in f];n=(len(I)+1)//2 if len(I)>5 else len(I)
while len(I)%n: I.append(I[0]*0)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,90])
