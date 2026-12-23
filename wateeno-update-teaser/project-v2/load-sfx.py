import glob,subprocess,numpy as np,os
os.makedirs('sfx2',exist_ok=True)
for f in sorted(glob.glob('pack/Ihsan*/*/*.mp3')):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout
    a=np.frombuffer(r,np.float32).reshape(-1,2);k='-'.join(os.path.basename(f).split('-')[:3 if os.path.basename(f)[:3] in('ui-','sub') else 2]);np.save(f'sfx2/{k}.npy',a)
    m=np.abs(a).max(1);h=4800;e=[m[i:i+h].max() for i in range(0,len(m),h)];M=m.max()
    X=np.abs(np.fft.rfft(a.mean(1)));fr=np.fft.rfftfreq(len(a),1/48000);c=(X*fr).sum()/X.sum()
    print(k,'len',round(len(a)/48000,2),'pk@',round(m.argmax()/48000,2),round(float(M),2),'on',round(float(np.argmax(m>.1*M))/48000,2),'cent',int(c),''.join('%d'%(x*9.9/M) for x in e[:50]))
