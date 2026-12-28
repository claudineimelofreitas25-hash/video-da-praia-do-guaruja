import sys;sys.path.insert(0,'scripts')
import cv2,numpy as np,render as R
from PIL import Image,ImageDraw,ImageFont,ImageFilter
c=cv2.VideoCapture('w/in.mp4');c.set(1,int(182.4*30));fs=[c.read()[1]]
f=cv2.bilateralFilter(fs[0],5,14,3)
g,_=R.view(f,1.08,.45,.62);g=np.clip(R.grade(R.sharp(g))*1.06,0,255).astype(np.uint8)
im=Image.fromarray(g[...,::-1]).convert('RGBA')
# escurece de leve o topo (céu) p/ o texto
gr=np.zeros((1080,1920,4),np.uint8);gr[...,3]=(170*np.clip(1-np.arange(1080)/520,0,1))[:,None];gr[...,:3]=(4,30,60)
im=Image.alpha_composite(im,Image.fromarray(gr))
def T(t,x,y,s,fill,rot=0,sw=14):
    global im
    ft=ImageFont.truetype(R.A,s);l=Image.new('RGBA',im.size);d=ImageDraw.Draw(l);d.text((x+8,y+12),t,font=ft,fill=(0,0,0,200),stroke_width=sw,stroke_fill=(0,0,0,200),anchor='ls')
    l=l.filter(ImageFilter.GaussianBlur(8));d=ImageDraw.Draw(l);d.text((x,y),t,font=ft,fill=fill,stroke_width=sw,stroke_fill=(8,18,32),anchor='ls')
    im=Image.alpha_composite(im,l.rotate(rot,resample=Image.BICUBIC,center=(x,y)));return ft.getlength(t)
T('SEGUNDA-FEIRA E JÁ',70,215,165,R.WH)
T('LOTOU!',60,600,390,R.Y,0,20)
# etiqueta
ft=ImageFont.truetype(R.A,112);w=ft.getlength('GUARUJÁ - SP');d=ImageDraw.Draw(im);d.rounded_rectangle((70,860,70+w+80,1020),24,fill=(225,38,38));d.text((110+w/2,938),'GUARUJÁ - SP',font=ft,fill='white',anchor='mm')
im.convert('RGB').resize((1280,720),Image.LANCZOS).save('w/capa.jpg',quality=93)
