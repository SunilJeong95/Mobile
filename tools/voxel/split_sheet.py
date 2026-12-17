"""Cuts a two-view sheet into NAME_f.png and NAME_b.png with a transparent background. python split_sheet.py SHEET.png...
"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as N
for f in sys.argv[1:]:
    a=Image.open(f).convert('RGB'); R=np.array(a).astype(int); h=R.shape[1]//2
    cols=(np.abs(R-np.median(R[:6].reshape(-1,3),0)).max(2)>60).sum(0); m=R.shape[1]//2; gap=m-150+int(np.argmin(np.convolve(cols[m-150:m+150],np.ones(15),'same')))
    for tag,r in (('f',R[:,:gap]),('b',R[:,gap:])):
        bg=np.median(np.r_[r[:6].reshape(-1,3),r[-6:].reshape(-1,3)],0)
        blue=((r[...,2]-np.maximum(r[...,0],r[...,1])>60)&(np.abs(r-bg).max(2)<90))|(np.abs(r-bg).max(2)<40)
        l,_=N.label(blue); edge=set(np.r_[l[0],l[-1],l[:,0],l[:,-1]])-{0}; sz=N.sum(blue,l,range(l.max()+1))
        fg=~(np.isin(l,list(edge))|(blue&(sz[l]>60))); l,n=N.label(fg); s=N.sum(fg,l,range(1,n+1)); fg=np.isin(l,1+np.where(s>s.max()*.02)[0]); fg=N.binary_erosion(fg,iterations=2)
        c=r.copy(); e=fg&~N.binary_erosion(fg,iterations=4); sp=e&(c[...,2]>np.maximum(c[...,0],c[...,1])+12); c[...,2]=np.where(sp,np.maximum(c[...,0],c[...,1])+4,c[...,2])
        Image.fromarray(np.dstack([c.astype('uint8'),(fg*255).astype('uint8')])).save(f[:-4]+f'_{tag}.png'); print(f,tag,gap,round(fg.mean(),2))
