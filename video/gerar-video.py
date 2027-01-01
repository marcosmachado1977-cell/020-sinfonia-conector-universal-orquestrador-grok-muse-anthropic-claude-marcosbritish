#!/usr/bin/env python3
"""Vídeo local Sinfonia — Conector Universal Orquestrador (centro de cabos).
Gera frames com PIL e encoda com ffmpeg. Sem rede, sem login, sem custo.
"""
import math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 720, 1280, 24, 40
OUT = Path(__file__).parent / "Sinfonia-Conector-Universal-Centro-de-Cabos-@marcosbritish-2027-01-01.mp4"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
NAVY=(6,16,38); NAVY2=(10,28,64); GOLD=(212,175,55); BLUE=(80,170,255)
WHITE=(245,248,255); MUTED=(170,190,220); GREEN=(70,220,150)

def font(p,s): return ImageFont.truetype(p,s)
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def fade(t,a,b): return ease((t-a)/(b-a)) if b>a else 1
def mix(c1,c2,k): return tuple(int(a+(b-a)*k) for a,b in zip(c1,c2))
def alpha(c,k,bg=NAVY): return mix(bg,c,clamp(k))

def center_text(d, xy, text, f, fill):
    bb=d.textbbox((0,0),text,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]
    d.text((xy[0]-w/2-bb[0], xy[1]-h/2-bb[1]), text, font=f, fill=fill)

def bracket_box(d, cx, cy, w, h, label, k=1, accent=GOLD, fs=30, sub=None):
    if k<=0: return
    s=0.7+0.3*ease(k); w2,h2=w*s,h*s
    x0,y0,x1,y1=cx-w2/2,cy-h2/2,cx+w2/2,cy+h2/2
    d.rectangle([x0,y0,x1,y1], fill=alpha(NAVY2,k), outline=alpha(accent,k), width=3)
    # clips (grampos) quadrados nas laterais
    for x in (x0,x1):
        d.rectangle([x-5,cy-16,x+5,cy+16], fill=alpha(accent,k))
    center_text(d,(cx,cy-(12 if sub else 0)),label,font(FB,fs),alpha(WHITE,k))
    if sub: center_text(d,(cx,cy+24),sub,font(FR,16),alpha(MUTED,k))

def cable(d, p1, p2, t, k=1, color=BLUE, phase=0):
    if k<=0: return
    # cabo ortogonal tipo n8n: sai, dobra, chega
    mx=(p1[0]+p2[0])/2
    pts=[p1,(mx,p1[1]),(mx,p2[1]),p2]
    # desenha só a fração k do caminho
    segs=[]; total=0
    for a,b in zip(pts,pts[1:]):
        L=abs(b[0]-a[0])+abs(b[1]-a[1]); segs.append((a,b,L)); total+=L
    alvo=total*ease(k); feito=0
    for a,b,L in segs:
        if feito>=alvo: break
        f=min(1,(alvo-feito)/L) if L else 1
        end=(a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
        d.line([a,end], fill=alpha(color,0.85), width=4)
        feito+=L
    # pulsos viajando
    if k>=1:
        for i in range(2):
            u=((t*0.35+phase+i*0.5)%1)*total; acc=0
            for a,b,L in segs:
                if acc+L>=u:
                    f=(u-acc)/L if L else 0
                    x,y=a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
                    d.rectangle([x-6,y-6,x+6,y+6], fill=GOLD)
                    break
                acc+=L

CENTER=(360,600)
TOP=[("GROK",95),("MUSE",272),("CLAUDE",448),("ANTHROPIC",625)]
FREE=[("Groq",125,845),("Cerebras",360,845),("Mistral",595,845),
      ("OpenRouter",125,965),("Cohere",360,965),("HuggingFace",595,965)]
DEPTS=["Pesquisa","Jurídico","Marketing","Comunicação","Memória","App Store","Chamber","Loja"]

def caption(d,t):
    caps=[(0,5,"Um centro.","Todos os cabos."),
          (5,12,"Grok, Muse, Claude","e Anthropic ligados."),
          (12,20,"IAs gratuitas chegam","por containers e chaves free."),
          (20,28,"Os cabos se espalham","pelo projeto inteiro."),
          (28,34,"Não é só conversar:","tem programação."),
          (34,40,"Turno, dono, tarefa, entrega.","Sinfonia @marcosbritish")]
    for a,b,l1,l2 in caps:
        if a<=t<b:
            k=min(fade(t,a,a+0.6), 1-fade(t,b-0.6,b)) if b<40 else fade(t,a,a+0.6)
            d.rectangle([40,1075,680,1235], fill=alpha(NAVY2,k), outline=alpha(GOLD,k), width=2)
            center_text(d,(360,1135),l1,font(FB,36),alpha(WHITE,k))
            center_text(d,(360,1190),l2,font(FB,30),alpha(GOLD,k))

def frame(t):
    img=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
    # grade de fundo quadrada
    for x in range(0,W,60): d.line([(x,0),(x,H)],fill=(12,30,66),width=1)
    for y in range(0,H,60): d.line([(0,y),(W,y)],fill=(12,30,66),width=1)
    # título
    k=fade(t,0,1)
    center_text(d,(360,80),"SINFONIA",font(FB,58),alpha(GOLD,k))
    center_text(d,(360,140),"[ conector::universal ]",font(FM,30),alpha(BLUE,k))
    center_text(d,(360,185),"orquestrador",font(FR,28),alpha(MUTED,k))

    # cabos topo (5-12s) permanecem
    topk=(1-fade(t,20,22))+fade(t,34,36)
    for i,(name,x) in enumerate(TOP):
        kk=fade(t,5+i*0.8,6.2+i*0.8)*min(1,topk)
        cable(d,(x,300),(CENTER[0],CENTER[1]-55),t,kk,BLUE,i*0.17)
    for i,(name,x) in enumerate(TOP):
        kk=fade(t,5+i*0.8,6.2+i*0.8)*min(1,topk)
        bracket_box(d,x,300,170,72,name,kk,BLUE,22)

    # IAs gratuitas (12-20s), somem aos 20-22
    out=1-fade(t,20,22)
    for i,(name,x,y) in enumerate(FREE):
        kk=fade(t,12+i*0.7,13.2+i*0.7)*out
        cable(d,(x,y-45),(CENTER[0],CENTER[1]+55),t,kk,GREEN,i*0.13)
    for i,(name,x,y) in enumerate(FREE):
        kk=fade(t,12+i*0.7,13.2+i*0.7)*out
        bracket_box(d,x,y,215,80,name,kk,GREEN,26,"container · chave free")

    # departamentos em círculo (20-28s) permanecem até 34, depois recolhem
    out2=1-fade(t,34,36)
    for i,name in enumerate(DEPTS):
        ang=-math.pi/2+i*2*math.pi/len(DEPTS)
        x,y=360+250*math.cos(ang),600+255*math.sin(ang)
        kk=fade(t,20+i*0.6,21.4+i*0.6)*out2
        # evita sobrepor topo: cabos mesmo assim, é a rede
        cable(d,CENTER,(x,y),t,kk,GOLD,i*0.11)
    for i,name in enumerate(DEPTS):
        ang=-math.pi/2+i*2*math.pi/len(DEPTS)
        x,y=360+250*math.cos(ang),600+255*math.sin(ang)
        kk=fade(t,20+i*0.6,21.4+i*0.6)*out2
        bracket_box(d,x,y,170,64,name,kk,GOLD,22)

    # programação (28-34s): tabela de turnos sobre a rede, centro encolhe visualmente
    if 28<=t<36:
        kk=fade(t,28,29)*(1-fade(t,34.5,36))
        rows=[("06h","Grok","pauta do dia"),("09h","Muse","orquestra + entrega"),
              ("12h","Claude","código via Git"),("15h","IAs free","volume nos cabos"),
              ("19h","Marcos","decide · humanos")]
        d.rectangle([70,760,650,1040],fill=alpha((8,22,52),kk),outline=alpha(GOLD,kk),width=3)
        center_text(d,(360,800),"[ programação::turnos ]",font(FM,30),alpha(GOLD,kk))
        for i,(h,quem,oque) in enumerate(rows):
            rk=fade(t,28.5+i*0.7,29.3+i*0.7)*kk
            y=855+i*40
            d.text((100,y-16),h,font=font(FM,26),fill=alpha(BLUE,rk))
            d.text((185,y-16),quem,font=font(FB,26),fill=alpha(WHITE,rk))
            d.text((345,y-16),oque,font=font(FR,24),fill=alpha(MUTED,rk))

    # centro por cima de tudo
    ck=fade(t,1.5,3)
    pulse=1+0.02*math.sin(t*2.2)
    bracket_box(d,CENTER[0],CENTER[1],int(380*pulse),120,"CENTRO DE CABOS",ck,GOLD,30,"n8n · fila · palavra nua")

    # final: anel dourado
    if t>=34:
        kk=fade(t,34,36)
        r=150+40*math.sin((t-34)*1.5)
        d.ellipse([360-r,600-r,360+r,600+r],outline=alpha(GOLD,kk*0.8),width=3)

    caption(d,t)
    return img

def main():
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(FPS),"-i","-","-f","lavfi","-i","anullsrc=channel_layout=stereo:sample_rate=44100",
         "-t",str(DUR),"-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",
         "-c:a","aac","-shortest","-movflags","+faststart",str(OUT)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for i in range(FPS*DUR):
        p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
    print(OUT, p.returncode)
    return p.returncode

if __name__=="__main__":
    sys.exit(main())
