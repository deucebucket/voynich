import cv2,numpy as np,sys
def sheet(names,out,marks,cols=15):
    tiles=[]
    for n in names:
        a=cv2.imread(f"{marks}/{n}.png",-1)
        if a is None: a=np.zeros((10,10,4),np.uint8)
        a=255-a[:,:,3]; h,w=a.shape; s=80/max(h,w)
        a=cv2.resize(a,(max(1,int(w*s)),max(1,int(h*s))),interpolation=cv2.INTER_AREA)
        t=np.full((95,85),255,np.uint8); t[:a.shape[0],:a.shape[1]]=a; cv2.putText(t,str(n),(2,92),0,0.35,100,1); tiles.append(t)
    while len(tiles)%cols: tiles.append(np.full((95,85),255,np.uint8))
    cv2.imwrite(out,np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0,len(tiles),cols)]))
if __name__=="__main__":
    marks,outp=sys.argv[1],sys.argv[2]
    sheet(list("abcde")+[str(i) for i in range(1,34)],outp+"_150.png",marks)
    for k,(a,b) in enumerate([(34,168),(169,303),(304,438),(439,483)]): sheet(list(range(a,b+1)),f"{outp}_{k}.png",marks)
