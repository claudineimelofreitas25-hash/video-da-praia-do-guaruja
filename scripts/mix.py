import subprocess
C=[0,4.72,10.84,12.99,18.35,25.46,31.03,33.14,37.97,40.45,43.61,48.67]
B=[0.1,3.35,7.1,9.05,13.15,19.15,24.2,26.15,30.15,32.15,36.6]
f='';n=len(B)
f+=f"[1:a]aresample=48000,highpass=f=80,asplit={n}"+''.join(f'[a{i}]' for i in range(n))+';'
for i in range(n):
    s=max(C[i]-.06,0);e=C[i+1]-.07 if i<n-1 else C[i+1];d=e-s
    f+=f"[a{i}]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-.04}:d=0.04,adelay={int(B[i]*2400)}:all=1[b{i}];"
    print(round(B[i]*2.4,2),round(B[i]*2.4+d,2))
f+=''.join(f'[b{i}]' for i in range(n))+f"amix=inputs={n}:normalize=0:duration=longest,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=1.5,loudnorm=I=-15:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo,apad,asplit[v][k];"
f+="[2:a]volume=-5dB[m];[m][k]sidechaincompress=threshold=0.02:ratio=7:attack=40:release=450[md];[v][md]amix=inputs=2:normalize=0:duration=shortest,atrim=0:96,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[o]"
subprocess.run(['ffmpeg','-v','error','-y','-i','w/video.mp4','-i','audio/narracao.mp3','-i','w/m.wav','-filter_complex',f,'-map','0:v','-map','[o]','-c:v','copy','-c:a','aac','-b:a','256k','-t','96','-movflags','+faststart','w/guaruja_youtube_16x9.mp4'],check=True)
