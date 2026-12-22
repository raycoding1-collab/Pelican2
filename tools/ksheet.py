"""ksheet.py NAME : contact sheets of the 4K stills, 6 per sheet -> scratchpad/pv/k*.jpg"""
import glob,cv2,numpy as np,os,sys
sys.path.insert(0,'/home/user/Pelican2/film'); from timeline import EDIT
D=f'/tmp/claude-0/s/515699210678/scratchpad/farm/{sys.argv[1]}/'; O='/tmp/claude-0/s/515699210678/scratchpad/pv/'
order=[e[0] for e in EDIT]; fs=[f for s in order for f in sorted(glob.glob(D+s+'_*.jpg'))]; print(len(fs))
for k in range(0,len(fs),6):
    ims=[]
    for f in fs[k:k+6]:
        i=cv2.resize(cv2.imread(f),(1280,536),interpolation=cv2.INTER_AREA); cv2.putText(i,os.path.basename(f)[:-4],(10,24),0,.7,(255,255,255),2,cv2.LINE_AA); ims.append(i)
    while len(ims)<6: ims.append(np.zeros((536,1280,3),np.uint8))
    cv2.imwrite(O+f'k{k//6}.jpg',np.vstack([np.hstack(ims[i:i+2]) for i in (0,2,4)]),[1,90])
