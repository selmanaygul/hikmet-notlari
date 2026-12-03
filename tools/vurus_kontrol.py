import sys, subprocess, numpy as np
from scipy.ndimage import median_filter
from scipy.signal import stft
def load(f, start=0, dur=25):
    raw=subprocess.run(['ffmpeg','-loglevel','error','-ss',str(start),'-i',f,'-t',str(dur),'-ac','1','-ar','22050','-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).astype(float)/32768
for f in sys.argv[1:]:
    x=load(f)
    _,_,Z=stft(x,22050,nperseg=1024,noverlap=768); M=np.abs(Z)
    H=median_filter(M,size=(1,17)); P=median_filter(M,size=(17,1))
    mp=P**2/(H**2+P**2+1e-12); perc=(mp*M**2).sum()/(M**2).sum()
    # per-frame percussive energy, count sharp peaks
    pe=(mp*M**2).sum(0); pe=pe/ (pe.mean()+1e-12)
    peaks=((pe[1:-1]>pe[:-2])&(pe[1:-1]>pe[2:])&(pe[1:-1]>4)).sum()
    print(f"{f.split('/')[-1]:14s} perc_ratio={perc:.2f} strong_transients={peaks}")
