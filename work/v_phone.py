# screens drawn outside Blender: p2 (a group chat that will not stop, words hidden) and s12 (a running emergency call)
import os,math
from PIL import Image,ImageDraw,ImageFont
from v_edl import NEED
W,H=1026,2166; T=[.9,1.9,2.75,3.45,4.05,4.6,5.1,5.55,5.98,6.4,6.8,7.2]
KIND=['New message','New message','2 new messages','New message','Photo','3 new messages','New message','Photo','5 new messages','New message','2 new messages','9 new messages'] # what a phone shows with previews off
HN='/System/Library/Fonts/HelveticaNeue.ttc'
F=lambda s,b=0:ImageFont.truetype(HN,s,index=(0,1,10)[b]) # regular, bold, medium
def bg(): # dim wallpaper: a slow blue-black slope, no picture
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H): k=y/H; d.line((0,y,W,y),fill=(int(7+9*k),int(9+11*k),int(16+17*k)))
    return im
def status(d,c=(214,218,226),clock=True):
    if clock: d.text((92,58),'11:47',font=F(44,1),fill=c)
    d.ellipse((W/2-26,56,W/2+26,108),fill=(1,1,2)); d.ellipse((W/2-9,73,W/2+9,91),fill=(10,12,22)); x=W-250
    for i in range(4): d.rounded_rectangle((x+i*15,96-10-i*8,x+i*15+10,98),3,fill=c)
    for r in(30,20,10): d.arc((x+78-r,92-r,x+78+r,92+r),225,315,fill=c,width=6)
    d.ellipse((x+74,86,x+82,94),fill=c); d.rounded_rectangle((x+120,66,x+178,98),9,outline=c,width=3); d.rounded_rectangle((x+126,72,x+150,92),4,fill=c); d.rectangle((x+181,76,x+185,88),fill=c)
def bubble(d,x,y,s,a):
    f=lambda c:tuple(int(v*a) for v in c); d.rounded_rectangle((x,y,x+s,y+s),s*.24,fill=f((62,170,84))); w=f((240,244,240)); d.ellipse((x+s*.18,y+s*.20,x+s*.82,y+s*.72),fill=w); d.polygon([(x+s*.28,y+s*.60),(x+s*.24,y+s*.82),(x+s*.48,y+s*.68)],fill=w)
def p2():
    os.makedirs('cache/p2',exist_ok=True); last=None; h=178; gap=16
    for f in range(1,NEED['p2']+1):
        t=(f-1)/24; k=sum(t>=x for x in T); u=min(1,(t-T[k-1])/.30) if k else 0; e=1-(1-u)**3; key=(k,round(e,3))
        if key!=last:
            im=bg(); d=ImageDraw.Draw(im); status(d,clock=False); d.text((W/2,300),'Tuesday',font=F(50,2),fill=(196,202,214),anchor='mm'); d.text((W/2,440),'11:47',font=F(210,2),fill=(236,239,246),anchor='mm'); y=640-(1-e)*(h+gap) if k else 0
            for j in range(k): # newest on top, older ones pushed down
                if y>H: break
                a=e if j==0 else 1.; L=Image.new('L',(W-64,h),0); ImageDraw.Draw(L).rounded_rectangle((0,0,W-65,h-1),44,fill=int(255*a)); C=Image.new('RGB',(W-64,h),(44,48,60)); q=ImageDraw.Draw(C); bubble(q,30,38,102,1.)
                q.text((162,42),'Group Message',font=F(42,1),fill=(238,240,245)); q.text((W-64-36,46),('now' if j<2 else '1m ago' if j<4 else f'{j-2}m ago'),font=F(34),fill=(158,163,176),anchor='ra'); q.text((162,96),KIND[(k-1-j)%len(KIND)],font=F(42),fill=(206,210,219)); im.paste(C,(32,int(y)),L); y+=h+gap
            last=key
        im.save(f'cache/p2/s_{f:04d}.png',compress_level=1)
def icon(d,k,x,y,c):
    if k=='mute': d.rounded_rectangle((x-15,y-44,x+15,y+8),15,fill=c); d.arc((x-30,y-26,x+30,y+26),0,180,fill=c,width=7); d.line((x,y+26,x,y+44),fill=c,width=7); d.line((x-20,y+44,x+20,y+44),fill=c,width=7); d.line((x-38,y-42,x+38,y+42),fill=(40,44,52),width=16); d.line((x-38,y-42,x+38,y+42),fill=c,width=7)
    if k=='keypad': [d.ellipse((x+i*26-8,y+j*26-8,x+i*26+8,y+j*26+8),fill=c) for i in(-1,0,1) for j in(-1,0,1)]
    if k=='speaker': d.polygon([(x-40,y-14),(x-22,y-14),(x+2,y-36),(x+2,y+36),(x-22,y+14),(x-40,y+14)],fill=c); [d.arc((x-r,y-r,x+r,y+r),-42,42,fill=c,width=7) for r in(20,36,52)]
def s12():
    os.makedirs('cache/s12',exist_ok=True); last=None
    for f in range(1,NEED['s12']+1):
        s=7+int((f-1)/24)
        if s!=last:
            im=bg(); d=ImageDraw.Draw(im); status(d); d.text((W/2,360),'Emergency Call',font=F(78,1),fill=(238,240,245),anchor='mm'); d.text((W/2,600),'911',font=F(300,2),fill=(255,255,255),anchor='mm'); d.text((W/2,850),f'00:{s:02d}',font=F(132,2),fill=(226,230,238),anchor='mm')
            for x,k in((220,'mute'),(513,'keypad'),(806,'speaker')): on=k=='speaker'; d.ellipse((x-104,1290-104,x+104,1290+104),fill=(232,235,240) if on else (44,49,60)); icon(d,k,x,1290,(22,26,34) if on else (232,235,240)); d.text((x,1440),k,font=F(38,2),fill=(190,195,206),anchor='mm')
            x,y=W/2,1790; d.ellipse((x-124,y-124,x+124,y+124),fill=(222,44,36)); d.arc((x-62,y-26,x+62,y+82),200,340,fill=(255,250,248),width=26); [d.rounded_rectangle((x+q*56-22,y-10,x+q*56+22,y+26),10,fill=(255,250,248)) for q in(-1,1)]; last=s
        im.save(f'cache/s12/s_{f:04d}.png',compress_level=1)
if __name__=='__main__': p2(); s12()
