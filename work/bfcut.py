import cv2,numpy as np
im=cv2.imread('dl/img/langes_full.jpg'); k=im.shape[1]/1920; X0,Y0,X1,Y1=[int(v*k) for v in(700,262,1080,640)]; c=im[Y0:Y1,X0:X1].copy(); f=lambda P:np.array([[(x*k-X0),(y*k-Y0)] for x,y in P],np.int32)
poly=f([(836,512),(835,470),(845,415),(858,350),(876,302),(903,277),(925,287),(952,312),(978,347),(992,374),(1003,402),(1027,405),(1052,425),(1064,455),(1062,492),(1052,522),(1046,543),(1000,545),(962,548),(985,562),(1012,580),(1016,594),(985,600),(930,588),(905,592),(872,590),(848,574),(832,552),(810,535),(800,516),(815,502)])
m=np.full(c.shape[:2],cv2.GC_BGD,np.uint8); a=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(a,[poly],1); m[cv2.dilate(a,np.ones((17,17)))>0]=cv2.GC_PR_BGD; m[a>0]=cv2.GC_PR_FGD; m[cv2.erode(a,np.ones((15,15)))>0]=cv2.GC_FGD
cv2.grabCut(c,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); A=((m==1)|(m==3)).astype(np.uint8)*255; n,l,s,_=cv2.connectedComponentsWithStats(A); A=(l==1+np.argmax(s[1:,4])).astype(np.uint8)*255
for P in([(812,512),(790,512),(765,528),(738,555),(712,581)],[(808,516),(785,538),(765,568),(745,600),(731,624)]): cv2.polylines(A,[f(P)],False,255,int(4*k),cv2.LINE_AA)
for P in([(840,560),(845,590),(850,606)],[(870,585),(868,600),(866,610)],[(900,588),(910,602),(914,612)]): cv2.polylines(A,[f(P)],False,255,int(3*k),cv2.LINE_AA)
A=cv2.GaussianBlur(A,(0,0),1.1); o=np.dstack([c,A]); cv2.imwrite('assets/langes.png',o); bg=np.full_like(c,(120,140,150)); v=(c*(A[...,None]/255.)+bg*(1-A[...,None]/255.)).astype(np.uint8); cv2.imwrite('docs/bf.png',cv2.resize(v,None,fx=1.4,fy=1.4)); print(o.shape)
